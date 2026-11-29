from typing import Literal

from fastapi import APIRouter, HTTPException

from voyager_tracker.schemas.timeline import TimelineResponse
from voyager_tracker.services.timeline import TimelineDataError, get_timeline

router = APIRouter(prefix="/api", tags=["timeline"])


@router.get("/timeline")
def timeline(
    spacecraft_id: Literal["voyager-1", "voyager-2"] | None = None,
) -> TimelineResponse:
    try:
        return get_timeline(spacecraft_id)
    except TimelineDataError as exc:
        raise HTTPException(
            status_code=500,
            detail="Curated timeline data is unavailable.",
        ) from exc
