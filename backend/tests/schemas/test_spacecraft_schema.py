from datetime import UTC, datetime

import pytest
from pydantic import ValidationError

from voyager_tracker.schemas.spacecraft import SpacecraftResponse, SpacecraftState


def make_state() -> SpacecraftState:
    # 3-4-0 and 6-8-0 triangles give exact magnitudes of 5 and 10.
    return SpacecraftState(
        epoch_utc=datetime(2026, 10, 19, tzinfo=UTC),
        julian_date=2461332.5,
        x_km=3.0,
        y_km=4.0,
        z_km=0.0,
        vx_km_s=6.0,
        vy_km_s=8.0,
        vz_km_s=0.0,
    )


def test_distance_and_speed_are_vector_magnitudes():
    state = make_state()

    assert state.distance_from_sun_km == 5.0
    assert state.speed_relative_to_sun_km_s == 10.0


def test_derived_values_are_serialized():
    dumped = make_state().model_dump()

    assert dumped["distance_from_sun_km"] == 5.0
    assert dumped["speed_relative_to_sun_km_s"] == 10.0


@pytest.mark.parametrize(
    ("field", "message"),
    [
        ("position", "Distance from Sun is non-finite"),
        ("velocity", "Speed relative to Sun is non-finite"),
    ],
)
def test_overflowing_derived_magnitudes_are_rejected(field, message):
    values = make_state().model_dump()
    if field == "position":
        values.update(x_km=1.7e308, y_km=1.7e308, z_km=1.7e308)
    else:
        values.update(vx_km_s=1.7e308, vy_km_s=1.7e308, vz_km_s=1.7e308)

    with pytest.raises(ValidationError, match=message):
        SpacecraftState(**values)


def test_spacecraft_response_exposes_provenance_and_state():
    response = SpacecraftResponse(
        spacecraft="Voyager 1",
        source="NASA/JPL Horizons",
        origin="Sun",
        frame="ICRF",
        time_scale="UTC",
        position_unit="km",
        velocity_unit="km/s",
        correction="geometric",
        earth_origin="Earth center",
        earth_distance_km=299792458.0,
        one_way_light_time_seconds=1000.0,
        round_trip_light_time_seconds=2000.0,
        light_time_method="geometric approximation",
        retrieved_at_utc=datetime(2026, 10, 19, 2, tzinfo=UTC),
        state=make_state(),
    )
    serialized = response.model_dump(mode="json")

    assert serialized["spacecraft"] == "Voyager 1"
    assert serialized["source"] == "NASA/JPL Horizons"
    assert serialized["origin"] == "Sun"
    assert serialized["frame"] == "ICRF"
    assert serialized["time_scale"] == "UTC"
    assert serialized["position_unit"] == "km"
    assert serialized["velocity_unit"] == "km/s"
    assert serialized["correction"] == "geometric"
    assert serialized["earth_origin"] == "Earth center"
    assert serialized["earth_distance_km"] == 299792458.0
    assert serialized["one_way_light_time_seconds"] == 1000.0
    assert serialized["round_trip_light_time_seconds"] == 2000.0
    assert serialized["light_time_method"] == "geometric approximation"
    assert serialized["retrieved_at_utc"] == "2026-10-19T02:00:00Z"
    assert serialized["state"]["epoch_utc"] == "2026-10-19T00:00:00Z"
    assert serialized["state"]["distance_from_sun_km"] == 5.0
    assert serialized["state"]["speed_relative_to_sun_km_s"] == 10.0


@pytest.mark.parametrize(
    ("field", "value"),
    [
        ("earth_distance_km", float("inf")),
        ("one_way_light_time_seconds", float("nan")),
        ("round_trip_light_time_seconds", float("inf")),
    ],
)
def test_spacecraft_response_rejects_non_finite_earth_metrics(field, value):
    values = {
        "spacecraft": "Voyager 1",
        "source": "NASA/JPL Horizons",
        "origin": "Sun",
        "frame": "ICRF",
        "time_scale": "UTC",
        "position_unit": "km",
        "velocity_unit": "km/s",
        "correction": "geometric",
        "earth_origin": "Earth center",
        "earth_distance_km": 299792458.0,
        "one_way_light_time_seconds": 1000.0,
        "round_trip_light_time_seconds": 2000.0,
        "light_time_method": "geometric approximation",
        "retrieved_at_utc": datetime(2026, 10, 19, 2, tzinfo=UTC),
        "state": make_state(),
    }
    values[field] = value

    with pytest.raises(ValidationError, match="finite number"):
        SpacecraftResponse(**values)
