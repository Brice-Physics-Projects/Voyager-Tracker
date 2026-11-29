import json
from importlib.resources import files
from json import JSONDecodeError
from typing import Literal, cast

from pydantic import ValidationError

from voyager_tracker.schemas.timeline import MissionMilestone, TimelineResponse


class TimelineDataError(RuntimeError):
    """Curated timeline data is missing or invalid."""


def load_timeline() -> TimelineResponse:
    try:
        raw = (
            files("voyager_tracker.data")
            .joinpath("timeline.json")
            .read_text(encoding="utf-8")
        )
        payload = json.loads(raw)
        if not isinstance(payload, list):
            raise TimelineDataError("Timeline data must be a JSON list.")
        items = [
            MissionMilestone.model_validate(item)
            for item in cast("list[object]", payload)
        ]
        return TimelineResponse(
            source="NASA Voyager Mission Timeline",
            items=items,
        )
    except (JSONDecodeError, ValidationError) as exc:
        raise TimelineDataError("Timeline data is malformed.") from exc
    except (FileNotFoundError, OSError) as exc:
        raise TimelineDataError("Timeline data could not be loaded.") from exc


def get_timeline(
    spacecraft_id: Literal["voyager-1", "voyager-2"] | None = None,
) -> TimelineResponse:
    timeline = load_timeline()
    if spacecraft_id is None:
        return timeline

    name = "Voyager 1" if spacecraft_id == "voyager-1" else "Voyager 2"
    return TimelineResponse(
        source=timeline.source,
        items=[item for item in timeline.items if item.spacecraft in (name, "Both")],
    )
