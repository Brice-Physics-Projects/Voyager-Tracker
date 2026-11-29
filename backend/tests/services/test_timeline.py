import json

import pytest

from voyager_tracker.schemas.timeline import MissionMilestone, TimelineResponse
from voyager_tracker.services import timeline


def test_timeline_loads_from_package_resources():
    result = timeline.load_timeline()

    assert result.source == "NASA Voyager Mission Timeline"
    assert len(result.items) == 10
    assert result.items == sorted(result.items, key=lambda item: item.date)


def test_timeline_filters_by_spacecraft():
    voyager_1 = timeline.get_timeline("voyager-1")
    voyager_2 = timeline.get_timeline("voyager-2")

    assert voyager_1.items
    assert voyager_2.items
    assert all(item.spacecraft in ("Voyager 1", "Both") for item in voyager_1.items)
    assert all(item.spacecraft in ("Voyager 2", "Both") for item in voyager_2.items)


def test_timeline_rejects_out_of_order_items():
    items = [
        MissionMilestone.model_validate(
            {
                "spacecraft": "Voyager 1",
                "date": "2012-08-25",
                "title": "Later",
                "description": "Later event",
                "source_url": "https://science.nasa.gov/mission/voyager/timeline/",
            }
        ),
        MissionMilestone.model_validate(
            {
                "spacecraft": "Voyager 1",
                "date": "1977-09-05",
                "title": "Earlier",
                "description": "Earlier event",
                "source_url": "https://science.nasa.gov/mission/voyager/timeline/",
            }
        ),
    ]

    with pytest.raises(ValueError, match="chronological"):
        TimelineResponse(source="NASA Voyager Mission Timeline", items=items)


def test_malformed_timeline_is_reported(monkeypatch):
    def fail():
        raise json.JSONDecodeError("bad JSON", "", 0)

    monkeypatch.setattr(timeline.json, "loads", lambda raw: fail())

    with pytest.raises(timeline.TimelineDataError, match="malformed"):
        timeline.load_timeline()
