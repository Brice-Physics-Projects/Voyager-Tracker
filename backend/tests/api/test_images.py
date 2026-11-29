import httpx2
import pytest
from fastapi import HTTPException

from voyager_tracker.api.images import get_voyager_images
from voyager_tracker.schemas.images import VoyagerImage, VoyagerImageResponse
from voyager_tracker.services import nasa_images


def image_response():
    return VoyagerImageResponse(
        spacecraft="Voyager 1",
        source="NASA Image and Video Library",
        page=1,
        page_size=12,
        total_hits=1,
        items=[
            VoyagerImage(
                nasa_id="PIA17464",
                title="Voyager 1 Launch 1977",
                source_url="https://images-assets.nasa.gov/image/PIA17464/collection.json",
                image_url="https://images-assets.nasa.gov/image/PIA17464/PIA17464~large.jpg",
            )
        ],
    )


def test_images_route(client, monkeypatch):
    monkeypatch.setattr(
        nasa_images,
        "search_voyager_images",
        lambda spacecraft_id, page, page_size: image_response(),
    )

    response = client.get("/api/images?spacecraft_id=voyager-1&page=1&page_size=12")

    assert response.status_code == 200
    assert response.json()["items"][0]["nasa_id"] == "PIA17464"


def test_images_route_rejects_invalid_pagination(client):
    assert client.get("/api/images?page=0").status_code == 422
    assert client.get("/api/images?page_size=21").status_code == 422
    assert client.get("/api/images?spacecraft_id=voyager-3").status_code == 422


@pytest.mark.parametrize(
    ("error", "status"),
    [
        (nasa_images.NASAImageResponseError("bad report"), 502),
        (ValueError("bad state"), 502),
        (
            httpx2.ReadTimeout(
                "timeout",
                request=httpx2.Request("GET", "https://example.com"),
            ),
            504,
        ),
        (
            httpx2.ConnectError(
                "unavailable",
                request=httpx2.Request("GET", "https://example.com"),
            ),
            503,
        ),
    ],
)
def test_images_route_maps_errors(monkeypatch, error, status):
    def fail(**kwargs):
        raise error

    monkeypatch.setattr(nasa_images, "search_voyager_images", fail)

    with pytest.raises(HTTPException) as exc:
        get_voyager_images()

    assert exc.value.status_code == status
