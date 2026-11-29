import csv
import logging
import os
from dataclasses import dataclass
from datetime import UTC, datetime, timedelta
from json import JSONDecodeError
from math import hypot, isfinite
from threading import Lock
from typing import Final, Literal, cast

import httpx2

from voyager_tracker.schemas.spacecraft import SpacecraftResponse, SpacecraftState

HORIZONS_URL: Final = "https://ssd.jpl.nasa.gov/api/horizons.api"

# Fixed sample query: Voyager 1, Sun-centered geometric ICRF state vectors.
VOYAGER_1_SAMPLE_PARAMS: Final[dict[str, str]] = {
    "format": "json",
    "COMMAND": "'-31'",
    "OBJ_DATA": "'YES'",
    "MAKE_EPHEM": "'YES'",
    "EPHEM_TYPE": "'VECTORS'",
    "CENTER": "'500@10'",
    "START_TIME": "'2026-10-19 00:00'",
    "STOP_TIME": "'2026-10-19 01:00'",
    "STEP_SIZE": "'1 h'",
    "TIME_TYPE": "'UT'",
    "REF_SYSTEM": "'ICRF'",
    "REF_PLANE": "'FRAME'",
    "OUT_UNITS": "'KM-S'",
    "VEC_CORR": "'NONE'",
    "VEC_TABLE": "'2'",
    "CSV_FORMAT": "'YES'",
}

VOYAGER_1_EARTH_PARAMS: Final[dict[str, str]] = {
    **VOYAGER_1_SAMPLE_PARAMS,
    "CENTER": "'500@399'",
}

VOYAGER_2_SAMPLE_PARAMS: Final[dict[str, str]] = {
    **VOYAGER_1_SAMPLE_PARAMS,
    "COMMAND": "'-32'",
}

VOYAGER_2_EARTH_PARAMS: Final[dict[str, str]] = {
    **VOYAGER_2_SAMPLE_PARAMS,
    "CENTER": "'500@399'",
}

_SUPPORTED_TIME_PARAMS: Final = {"START_TIME", "STOP_TIME", "STEP_SIZE", "TIME_TYPE"}
SPEED_OF_LIGHT_KM_S: Final = 299_792.458
LOGGER = logging.getLogger(__name__)


@dataclass(frozen=True)
class _CacheEntry:
    response: SpacecraftResponse
    expires_at_utc: datetime


_STATE_CACHE: dict[tuple[str, str, str], _CacheEntry] = {}
_STATE_CACHE_LOCK = Lock()
_STATE_REFRESH_LOCKS: dict[
    tuple[str, str, str],
    Lock,
] = {}


class HorizonsResponseError(RuntimeError):
    """Horizons returned an error or an invalid response."""


def validate_spacecraft_params(
    spacecraft_id: str,
    params: dict[str, str],
) -> None:
    """Reject params that would invalidate the fixed scientific conventions."""
    sample_params = (
        VOYAGER_1_SAMPLE_PARAMS
        if spacecraft_id == "voyager-1"
        else VOYAGER_2_SAMPLE_PARAMS
    )
    name = "Voyager 1" if spacecraft_id == "voyager-1" else "Voyager 2"
    for key, value in params.items():
        if key not in sample_params:
            raise ValueError(f"Unsupported {name} query parameter: {key}")
        if key not in _SUPPORTED_TIME_PARAMS and value != sample_params[key]:
            raise ValueError(f"{name} query parameter {key} is not supported.")
    if params.get("TIME_TYPE", sample_params["TIME_TYPE"]) != "'UT'":
        raise ValueError(f"{name} state parsing requires UT epochs.")


def validate_voyager_1_params(params: dict[str, str]) -> None:
    validate_spacecraft_params("voyager-1", params)


def validate_spacecraft_report(spacecraft_id: str, report: str) -> None:
    """Reject reports whose conventions do not match public response metadata."""
    name = "Voyager 1" if spacecraft_id == "voyager-1" else "Voyager 2"
    command = "-31" if spacecraft_id == "voyager-1" else "-32"
    conventions = (
        (f"Target body name: {name} (spacecraft) ({command})", "target"),
        ("Center body name: Sun (10)", "origin"),
        ("Reference frame : ICRF", "frame"),
        ("Output units    : KM-S", "units"),
        ("Output type     : GEOMETRIC cartesian states", "correction"),
    )
    for marker, convention in conventions:
        if marker not in report:
            raise HorizonsResponseError(
                f"Horizons returned an unexpected {convention} convention."
            )


def validate_voyager_1_report(report: str) -> None:
    validate_spacecraft_report("voyager-1", report)


def validate_spacecraft_earth_report(spacecraft_id: str, report: str) -> None:
    """Reject Earth reports missing the target, origin, frame, units or correction."""
    name = "Voyager 1" if spacecraft_id == "voyager-1" else "Voyager 2"
    command = "-31" if spacecraft_id == "voyager-1" else "-32"
    conventions = (
        (f"Target body name: {name} (spacecraft) ({command})", "target"),
        ("Center body name: Earth (399)", "origin"),
        ("Reference frame : ICRF", "frame"),
        ("Output units    : KM-S", "units"),
        ("Output type     : GEOMETRIC cartesian states", "correction"),
    )
    for marker, convention in conventions:
        if marker not in report:
            raise HorizonsResponseError(
                f"Horizons returned an unexpected Earth {convention} convention."
            )


def validate_voyager_1_earth_report(report: str) -> None:
    validate_spacecraft_earth_report("voyager-1", report)


def fetch_voyager_1(params: dict[str, str] | None = None) -> tuple[str, datetime]:
    """Fetch Voyager 1's report and record when the response was received."""
    with httpx2.Client(timeout=30.0) as client:
        response = client.get(
            HORIZONS_URL, params=VOYAGER_1_SAMPLE_PARAMS if params is None else params
        )
        retrieved_at = datetime.now(UTC)
        response.raise_for_status()

    try:
        payload: object = response.json()
    except JSONDecodeError as exc:
        raise HorizonsResponseError("Horizons returned invalid JSON.") from exc

    if not isinstance(payload, dict):
        raise HorizonsResponseError("Horizons returned an invalid response envelope.")

    envelope = cast("dict[str, object]", payload)
    if envelope.get("error"):
        raise HorizonsResponseError(f"Horizons error: {envelope['error']}")

    result = envelope.get("result")

    if not isinstance(result, str) or "$$SOE" not in result:
        raise HorizonsResponseError("Horizons did not return an ephemeris table.")

    if "UT~" in result.split("$$SOE", 1)[0]:
        raise HorizonsResponseError(
            "Horizons returned uncertain UT~ epochs, not confirmed UTC."
        )

    return result, retrieved_at


def extract_ephemeris_rows(report: str) -> list[str]:
    """Extract nonempty data rows between Horizons' table markers."""
    if "$$SOE" not in report or "$$EOE" not in report:
        raise ValueError("The report is missing ephemeris table markers.")

    table, end_marker, _ = report.split("$$SOE", 1)[1].partition("$$EOE")
    if not end_marker:
        raise ValueError("The ephemeris table markers are out of order.")

    rows = [line.strip() for line in table.splitlines() if line.strip()]
    if not rows:
        raise ValueError("The ephemeris table is empty.")
    return rows


def parse_ephemeris_row(row: str) -> SpacecraftState:
    """Convert a row from the fixed sample, whose UT epochs are known UTC."""
    fields = next(csv.reader([row], skipinitialspace=True), list[str]())

    # Horizons includes an empty field after the trailing comma.
    if fields and not fields[-1].strip():
        fields.pop()

    if len(fields) != 8:
        raise ValueError(f"Expected 8 ephemeris fields, received {len(fields)}.")

    return SpacecraftState(
        julian_date=float(fields[0]),
        epoch_utc=datetime.strptime(
            fields[1].strip(), "A.D. %Y-%b-%d %H:%M:%S.%f"
        ).replace(tzinfo=UTC),
        x_km=float(fields[2]),
        y_km=float(fields[3]),
        z_km=float(fields[4]),
        vx_km_s=float(fields[5]),
        vy_km_s=float(fields[6]),
        vz_km_s=float(fields[7]),
    )


def parse_voyager_1_report(report: str) -> list[SpacecraftState]:
    """Parse report rows whose UT epochs are known UTC."""
    try:
        rows = extract_ephemeris_rows(report)
        states = [parse_ephemeris_row(row) for row in rows]
    except (ValueError, csv.Error) as exc:
        raise HorizonsResponseError(
            "Horizons returned malformed ephemeris data."
        ) from exc
    now = datetime.now(UTC)
    if any(
        not datetime(1972, 1, 1, tzinfo=UTC) <= state.epoch_utc <= now
        for state in states
    ):
        raise HorizonsResponseError(
            "UT epochs before 1972 or in the future cannot be assumed UTC."
        )
    return states


def get_voyager_1_states(
    params: dict[str, str] | None = None,
) -> list[SpacecraftState]:
    """Fetch and parse Voyager 1 states, defaulting to the fixed sample."""
    if params is not None:
        validate_voyager_1_params(params)
    report, _ = fetch_voyager_1(params)
    states = parse_voyager_1_report(report)
    validate_voyager_1_report(report)
    return states


def get_voyager_2_states(
    params: dict[str, str] | None = None,
) -> list[SpacecraftState]:
    """Fetch and parse Voyager 2 states using the shared conventions."""
    if params is not None:
        validate_spacecraft_params("voyager-2", params)
    report, _ = fetch_voyager_1(VOYAGER_2_SAMPLE_PARAMS if params is None else params)
    states = parse_voyager_1_report(report)
    validate_spacecraft_report("voyager-2", report)
    return states


def current_voyager_1_params(now: datetime) -> dict[str, str]:
    """Request two hourly epochs ending at the most recent UTC hour."""
    if now.tzinfo is None or now.utcoffset() is None:
        raise ValueError("Current time must be timezone-aware.")
    end = now.astimezone(UTC).replace(minute=0, second=0, microsecond=0)
    start = end - timedelta(hours=1)
    if start < datetime(1981, 1, 1, tzinfo=UTC) or end >= datetime(
        2100, 1, 1, tzinfo=UTC
    ):
        raise ValueError("Current time is outside the supported Voyager 1 interval.")
    return {
        **VOYAGER_1_SAMPLE_PARAMS,
        "START_TIME": start.strftime("'%Y-%m-%d %H:%M'"),
        "STOP_TIME": end.strftime("'%Y-%m-%d %H:%M'"),
    }


def _fetch_current_spacecraft_state(
    spacecraft_id: Literal["voyager-1", "voyager-2"],
) -> SpacecraftResponse:
    """Fetch Sun/Earth states and build one public spacecraft response."""
    if spacecraft_id not in ("voyager-1", "voyager-2"):
        raise ValueError(f"Unsupported spacecraft ID: {spacecraft_id}")
    sample_params = (
        VOYAGER_1_SAMPLE_PARAMS
        if spacecraft_id == "voyager-1"
        else VOYAGER_2_SAMPLE_PARAMS
    )
    name = "Voyager 1" if spacecraft_id == "voyager-1" else "Voyager 2"
    time_params = current_voyager_1_params(datetime.now(UTC))
    params = {
        **sample_params,
        "START_TIME": time_params["START_TIME"],
        "STOP_TIME": time_params["STOP_TIME"],
    }
    report, retrieved_at = fetch_voyager_1(params)
    states = parse_voyager_1_report(report)
    expected = datetime.strptime(params["STOP_TIME"], "'%Y-%m-%d %H:%M'").replace(
        tzinfo=UTC
    )
    if (
        len(states) != 2
        or states[0].epoch_utc != expected - timedelta(hours=1)
        or states[1].epoch_utc != expected
    ):
        raise HorizonsResponseError("Horizons returned unexpected current-time epochs.")
    validate_spacecraft_report(spacecraft_id, report)

    earth_params = {
        **params,
        "CENTER": (
            VOYAGER_1_EARTH_PARAMS["CENTER"]
            if spacecraft_id == "voyager-1"
            else VOYAGER_2_EARTH_PARAMS["CENTER"]
        ),
    }
    earth_report, earth_retrieved_at = fetch_voyager_1(earth_params)
    earth_states = parse_voyager_1_report(earth_report)
    if (
        len(earth_states) != 2
        or earth_states[0].epoch_utc != states[0].epoch_utc
        or earth_states[1].epoch_utc != states[1].epoch_utc
    ):
        raise HorizonsResponseError(
            "Horizons returned unexpected Earth-relative epochs."
        )
    validate_spacecraft_earth_report(spacecraft_id, earth_report)
    earth_state = earth_states[-1]
    earth_distance_km = hypot(
        earth_state.x_km,
        earth_state.y_km,
        earth_state.z_km,
    )
    one_way_seconds = earth_distance_km / SPEED_OF_LIGHT_KM_S
    retrieved_at = max(retrieved_at, earth_retrieved_at)
    return SpacecraftResponse(
        spacecraft=name,
        source="NASA/JPL Horizons",
        origin="Sun",
        frame="ICRF",
        time_scale="UTC",
        position_unit="km",
        velocity_unit="km/s",
        correction="geometric",
        earth_origin="Earth center",
        earth_distance_km=earth_distance_km,
        one_way_light_time_seconds=one_way_seconds,
        round_trip_light_time_seconds=2 * one_way_seconds,
        light_time_method="geometric approximation",
        retrieved_at_utc=retrieved_at,
        cache_status="current",
        cache_expires_at_utc=retrieved_at,
        state=states[-1],
    )


def _cache_setting(name: str, default: float) -> float:
    raw = os.getenv(name)
    if raw is None:
        return default
    try:
        value = float(raw)
    except ValueError:
        return default
    if not isfinite(value) or value < 0:
        return default
    try:
        timedelta(seconds=value)
    except (OverflowError, ValueError):
        return default
    return value


def clear_current_state_cache() -> None:
    with _STATE_CACHE_LOCK:
        _STATE_CACHE.clear()
        _STATE_REFRESH_LOCKS.clear()


def get_current_spacecraft_state(
    spacecraft_id: Literal["voyager-1", "voyager-2"],
) -> SpacecraftResponse:
    """Use a short-lived shared response cache and bounded stale fallback."""
    if spacecraft_id not in ("voyager-1", "voyager-2"):
        raise ValueError(f"Unsupported spacecraft ID: {spacecraft_id}")

    time_params = current_voyager_1_params(datetime.now(UTC))
    key = (spacecraft_id, time_params["START_TIME"], time_params["STOP_TIME"])
    now = datetime.now(UTC)

    with _STATE_CACHE_LOCK:
        entry = _STATE_CACHE.get(key)
        if entry and entry.expires_at_utc > now:
            return entry.response.model_copy(deep=True)
        refresh_lock = _STATE_REFRESH_LOCKS.setdefault(key, Lock())

    with refresh_lock:
        now = datetime.now(UTC)
        with _STATE_CACHE_LOCK:
            entry = _STATE_CACHE.get(key)
            if entry and entry.expires_at_utc > now:
                return entry.response.model_copy(deep=True)
        try:
            response = _fetch_current_spacecraft_state(spacecraft_id)
        except Exception:
            LOGGER.warning(
                "Horizons refresh failed for %s; checking stale cache",
                spacecraft_id,
                exc_info=True,
            )
            with _STATE_CACHE_LOCK:
                stale_entry = _STATE_CACHE.get(key)
            if stale_entry:
                stale_limit = timedelta(
                    seconds=_cache_setting(
                        "VOYAGER_CACHE_MAX_STALE_SECONDS",
                        3600,
                    )
                )
                if (
                    datetime.now(UTC) - stale_entry.response.retrieved_at_utc
                    <= stale_limit
                ):
                    return stale_entry.response.model_copy(
                        deep=True,
                        update={
                            "cache_status": "stale",
                            "cache_expires_at_utc": stale_entry.expires_at_utc,
                        },
                    )
            raise

        ttl = timedelta(seconds=_cache_setting("VOYAGER_CACHE_TTL_SECONDS", 300))
        expires_at = datetime.now(UTC) + ttl
        cached = response.model_copy(
            update={
                "cache_status": "current",
                "cache_expires_at_utc": expires_at,
            }
        )
        isolated = cached.model_copy(deep=True)
        with _STATE_CACHE_LOCK:
            _STATE_CACHE[key] = _CacheEntry(isolated, expires_at)
        return isolated.model_copy(deep=True)


def get_current_voyager_1_state() -> SpacecraftResponse:
    """Fetch the most recent whole-hour Voyager 1 state."""
    return get_current_spacecraft_state("voyager-1")


def get_current_voyager_2_state() -> SpacecraftResponse:
    """Fetch the most recent whole-hour Voyager 2 state."""
    return get_current_spacecraft_state("voyager-2")


if __name__ == "__main__":
    for state in get_voyager_1_states():
        print(f"Epoch: {state.epoch_utc}")
        print(f"Distance from Sun: {state.distance_from_sun_km:,.0f} km")
        print(f"Speed relative to Sun: {state.speed_relative_to_sun_km_s:.3f} km/s")
        print()
