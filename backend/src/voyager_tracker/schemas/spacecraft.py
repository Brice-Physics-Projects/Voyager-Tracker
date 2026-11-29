from math import hypot, isfinite
from typing import Literal

from pydantic import (
    AwareDatetime,
    BaseModel,
    ConfigDict,
    computed_field,
    model_validator,
)


class SpacecraftState(BaseModel):
    """One Sun-relative geometric state in the ICRF frame."""

    model_config = ConfigDict(allow_inf_nan=False)

    epoch_utc: AwareDatetime
    julian_date: float

    x_km: float
    y_km: float
    z_km: float

    vx_km_s: float
    vy_km_s: float
    vz_km_s: float

    @model_validator(mode="after")
    def reject_overflowing_magnitudes(self):
        if not isfinite(hypot(self.x_km, self.y_km, self.z_km)):
            raise ValueError("Distance from Sun is non-finite.")
        if not isfinite(hypot(self.vx_km_s, self.vy_km_s, self.vz_km_s)):
            raise ValueError("Speed relative to Sun is non-finite.")
        return self

    @computed_field
    @property
    def distance_from_sun_km(self) -> float:
        return hypot(self.x_km, self.y_km, self.z_km)

    @computed_field
    @property
    def speed_relative_to_sun_km_s(self) -> float:
        return hypot(self.vx_km_s, self.vy_km_s, self.vz_km_s)


class SpacecraftResponse(BaseModel):
    """Public contract for a geometric Voyager 1 state from JPL Horizons."""

    model_config = ConfigDict(allow_inf_nan=False)

    spacecraft: Literal["Voyager 1", "Voyager 2"]
    source: Literal["NASA/JPL Horizons"]
    origin: Literal["Sun"]
    frame: Literal["ICRF"]
    time_scale: Literal["UTC"]
    position_unit: Literal["km"]
    velocity_unit: Literal["km/s"]
    correction: Literal["geometric"]
    earth_origin: Literal["Earth center"]
    earth_distance_km: float
    one_way_light_time_seconds: float
    round_trip_light_time_seconds: float
    light_time_method: Literal["geometric approximation"]
    retrieved_at_utc: AwareDatetime
    cache_status: Literal["current", "stale"] = "current"
    cache_expires_at_utc: AwareDatetime | None = None
    state: SpacecraftState


class UnavailableSpacecraft(BaseModel):
    spacecraft: Literal["Voyager 1", "Voyager 2"]
    detail: str


class SpacecraftSummary(BaseModel):
    spacecraft: list[SpacecraftResponse]
    unavailable: list[UnavailableSpacecraft]
