import os
from dataclasses import dataclass
from datetime import UTC, datetime, timedelta
from json import JSONDecodeError
from threading import Lock
from typing import Literal, cast

import httpx2

from voyager_tracker.schemas.images import VoyagerImage, VoyagerImageResponse

NASA_IMAGE_SEARCH_URL = "https://images-api.nasa.gov/search"
SPACECRAFT_QUERIES: dict[str, str] = {
    "voyager-1": "Voyager 1",
    "voyager-2": "Voyager 2",
}


class NASAImageResponseError(RuntimeError):
    """NASA returned an error or an invalid image response."""


@dataclass(frozen=True)
class _ImageCacheEntry:
    response: VoyagerImageResponse
    expires_at_utc: datetime


_IMAGE_CACHE: dict[tuple[str, int, int], _ImageCacheEntry] = {}
_IMAGE_CACHE_LOCK = Lock()


def clear_image_cache() -> None:
    with _IMAGE_CACHE_LOCK:
        _IMAGE_CACHE.clear()


def _ttl_seconds() -> float:
    raw = os.getenv("NASA_IMAGE_CACHE_TTL_SECONDS", "900")
    try:
        value = float(raw)
    except ValueError:
        return 900
    return value if 0 <= value <= 86400 else 900


def _parse_date(value: object) -> datetime | None:
    if not isinstance(value, str) or not value:
        return None
    try:
        return datetime.fromisoformat(value.replace("Z", "+00:00"))
    except ValueError:
        return None


def search_voyager_images(
    spacecraft_id: Literal["voyager-1", "voyager-2"],
    page: int = 1,
    page_size: int = 12,
) -> VoyagerImageResponse:
    query = SPACECRAFT_QUERIES.get(spacecraft_id)
    if query is None:
        raise ValueError("Unsupported spacecraft ID.")

    key = (spacecraft_id, page, page_size)
    now = datetime.now(UTC)
    with _IMAGE_CACHE_LOCK:
        entry = _IMAGE_CACHE.get(key)
        if entry and entry.expires_at_utc > now:
            return entry.response.model_copy(deep=True)

    params = {
        "q": query,
        "media_type": "image",
        "page": str(page),
        "page_size": str(page_size),
    }
    with httpx2.Client(timeout=30.0) as client:
        response = client.get(NASA_IMAGE_SEARCH_URL, params=params)
        retrieved_at = datetime.now(UTC)
        response.raise_for_status()

    try:
        payload: object = response.json()
    except JSONDecodeError as exc:
        raise NASAImageResponseError("NASA Images returned invalid JSON.") from exc
    if not isinstance(payload, dict):
        raise NASAImageResponseError("NASA Images returned an invalid response.")

    envelope = cast("dict[str, object]", payload)
    collection = envelope.get("collection")
    if not isinstance(collection, dict):
        raise NASAImageResponseError("NASA Images returned no collection.")
    collection = cast("dict[str, object]", collection)

    metadata = collection.get("metadata")
    metadata = cast("dict[str, object]", metadata) if isinstance(metadata, dict) else {}
    total_hits = metadata.get("total_hits", 0)
    if not isinstance(total_hits, int):
        raise NASAImageResponseError("NASA Images returned an invalid result count.")

    raw_items = collection.get("items")
    if not isinstance(raw_items, list):
        raise NASAImageResponseError("NASA Images returned invalid items.")

    items: list[VoyagerImage] = []
    raw_items = cast("list[object]", raw_items)
    for raw_item in raw_items:
        if not isinstance(raw_item, dict):
            continue
        item = cast("dict[str, object]", raw_item)
        data = item.get("data")
        links = item.get("links")
        if not isinstance(data, list) or not isinstance(links, list):
            continue
        data = cast("list[object]", data)
        links = cast("list[object]", links)
        record = next(
            (
                cast("dict[str, object]", entry)
                for entry in data
                if isinstance(entry, dict)
            ),
            None,
        )
        if record is None:
            continue

        nasa_id = record.get("nasa_id")
        title = record.get("title")
        if not isinstance(nasa_id, str) or not nasa_id:
            continue
        if not isinstance(title, str) or not title:
            continue

        source_url = item.get("href")
        if not isinstance(source_url, str) or not source_url:
            continue

        image_url: str | None = None
        thumbnail_url: str | None = None
        for raw_link in links:
            if not isinstance(raw_link, dict):
                continue
            link = cast("dict[str, object]", raw_link)
            href = link.get("href")
            rel = link.get("rel")
            render = link.get("render")
            if not isinstance(href, str):
                continue
            if rel in ("preview",) and render in ("image",):
                thumbnail_url = href
            if rel in ("alternate", "canonical") and render in ("image",):
                image_url = image_url or href
        if image_url is None:
            continue

        description = record.get("description")
        center = record.get("center")
        credit = record.get("secondary_creator")
        date_created = _parse_date(record.get("date_created"))
        items.append(
            VoyagerImage(
                nasa_id=nasa_id,
                title=title,
                description=description if isinstance(description, str) else None,
                date_created=date_created,
                center=center if isinstance(center, str) else None,
                credit=credit if isinstance(credit, str) else None,
                source_url=source_url,
                image_url=image_url,
                thumbnail_url=thumbnail_url,
            )
        )

    result = VoyagerImageResponse(
        spacecraft="Voyager 1" if spacecraft_id == "voyager-1" else "Voyager 2",
        source="NASA Image and Video Library",
        page=page,
        page_size=page_size,
        total_hits=total_hits,
        items=items,
    )
    expires_at = retrieved_at + timedelta(seconds=_ttl_seconds())
    with _IMAGE_CACHE_LOCK:
        _IMAGE_CACHE[key] = _ImageCacheEntry(result, expires_at)
    return result.model_copy(deep=True)
