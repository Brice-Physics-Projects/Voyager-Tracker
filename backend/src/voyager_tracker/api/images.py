from typing import Annotated, Literal

import httpx2
from fastapi import APIRouter, HTTPException, Query
from pydantic import BaseModel

from voyager_tracker.schemas.images import VoyagerImageResponse
from voyager_tracker.services import nasa_images

router = APIRouter(prefix="/api", tags=["images"])


class ImageErrorResponse(BaseModel):
    detail: str


@router.get(
    "/images",
    responses={
        502: {"model": ImageErrorResponse, "description": "Invalid upstream response"},
        503: {"model": ImageErrorResponse, "description": "NASA Images unavailable"},
        504: {"model": ImageErrorResponse, "description": "NASA Images timed out"},
    },
)
def get_voyager_images(
    spacecraft_id: Literal["voyager-1", "voyager-2"] = "voyager-1",
    page: Annotated[int, Query(ge=1, le=100)] = 1,
    page_size: Annotated[int, Query(ge=1, le=20)] = 12,
) -> VoyagerImageResponse:
    """Return bounded NASA Image and Video Library results for one Voyager."""
    try:
        return nasa_images.search_voyager_images(
            spacecraft_id=spacecraft_id,
            page=page,
            page_size=page_size,
        )
    except httpx2.TimeoutException as exc:
        raise HTTPException(
            status_code=504,
            detail="NASA Images request timed out.",
        ) from exc
    except httpx2.ConnectError as exc:
        raise HTTPException(
            status_code=503,
            detail="NASA Images is unavailable.",
        ) from exc
    except httpx2.HTTPStatusError as exc:
        raise HTTPException(
            status_code=502,
            detail="NASA Images returned an HTTP error.",
        ) from exc
    except httpx2.RequestError as exc:
        raise HTTPException(
            status_code=503,
            detail="NASA Images is unavailable.",
        ) from exc
    except (nasa_images.NASAImageResponseError, ValueError) as exc:
        raise HTTPException(
            status_code=502,
            detail="NASA Images returned invalid data.",
        ) from exc
