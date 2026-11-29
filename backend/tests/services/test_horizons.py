import json
import time
from concurrent.futures import ThreadPoolExecutor
from datetime import UTC, datetime, timedelta, timezone
from pathlib import Path
from typing import Literal, cast

import httpx2
import pytest

from voyager_tracker.core.config import cache_setting
from voyager_tracker.schemas.spacecraft import SpacecraftResponse, SpacecraftState
from voyager_tracker.services import horizons
from voyager_tracker.services.horizons import (
    HORIZONS_URL,
    VOYAGER_1_SAMPLE_PARAMS,
    extract_ephemeris_rows,
    parse_ephemeris_row,
)


@pytest.fixture
def horizons_fixture():
    path = (
        Path(__file__).parents[1]
        / "fixtures"
        / "horizons"
        / "voyager_1_sun_vectors_2026-10-19.json"
    )
    return json.loads(path.read_text(encoding="utf-8"))


@pytest.fixture(autouse=True)
def clear_state_cache():
    horizons.clear_current_state_cache()
    yield
    horizons.clear_current_state_cache()


def earth_test_report(fixture):
    report = fixture["response"]["result"]
    report = report.replace(
        "Center body name: Sun (10)",
        "Center body name: Earth (399)",
    )
    before, _, after = report.partition("$$SOE")
    _, _, after = after.partition("$$EOE")
    rows = (
        "2461332.500000000, A.D. 2026-Oct-19 00:00:00.0000, "
        "3, 4, 0, 0, 0, 0,\n"
        "2461332.541666667, A.D. 2026-Oct-19 01:00:00.0000, "
        "3, 4, 0, 0, 0, 0,\n"
    )
    return f"{before}$$SOE\n{rows}$$EOE{after}"


def cache_test_response():
    state = SpacecraftState(
        epoch_utc=datetime(2026, 10, 19, tzinfo=UTC),
        julian_date=2461332.5,
        x_km=3,
        y_km=4,
        z_km=0,
        vx_km_s=6,
        vy_km_s=8,
        vz_km_s=0,
    )
    return SpacecraftResponse(
        spacecraft="Voyager 1",
        source="NASA/JPL Horizons",
        origin="Sun",
        frame="ICRF",
        time_scale="UTC",
        position_unit="km",
        velocity_unit="km/s",
        correction="geometric",
        earth_origin="Earth center",
        earth_distance_km=5,
        one_way_light_time_seconds=5 / 299792.458,
        round_trip_light_time_seconds=10 / 299792.458,
        light_time_method="geometric approximation",
        retrieved_at_utc=datetime.now(UTC),
        state=state,
    )


def test_recorded_voyager_1_response(horizons_fixture):
    fixture = horizons_fixture
    assert fixture["metadata"]["url"] == HORIZONS_URL
    assert fixture["metadata"]["method"] == "GET"
    assert fixture["metadata"]["params"] == VOYAGER_1_SAMPLE_PARAMS
    assert fixture["metadata"]["http_status"] == 200
    assert fixture["response"]["signature"]["source"] == "NASA/JPL Horizons API"

    rows = extract_ephemeris_rows(fixture["response"]["result"])
    states = [parse_ephemeris_row(row) for row in rows]
    assert len(states) == 2
    assert states[0].epoch_utc == datetime(2026, 10, 19, tzinfo=UTC)
    assert states[1].epoch_utc == datetime(2026, 10, 19, 1, tzinfo=UTC)
    assert [
        (s.julian_date, s.x_km, s.y_km, s.z_km, s.vx_km_s, s.vy_km_s, s.vz_km_s)
        for s in states
    ] == [
        (
            2461332.5,
            -4.814738849405165e9,
            -2.469601236141591e10,
            5.451068564872480e9,
            -2.069749408670841,
            -16.39897608683458,
            3.606221284006005,
        ),
        (
            2461332.541666667,
            -4.814746300502325e9,
            -2.469607139772958e10,
            5.451081547268416e9,
            -2.069749013219709,
            -16.39897594870721,
            3.606220901825135,
        ),
    ]
    assert states[0].model_dump(mode="json")["epoch_utc"] == "2026-10-19T00:00:00Z"


def test_voyager_1_workflow_with_recorded_response(monkeypatch, horizons_fixture):
    fixture = horizons_fixture

    def respond(request):
        assert str(request.url.copy_with(query=None)) == fixture["metadata"]["url"]
        assert request.method == fixture["metadata"]["method"]
        params = dict(request.url.params)
        if params["CENTER"] == "'500@399'":
            earth = dict(fixture["response"])
            earth["result"] = earth_test_report(fixture)
            return httpx2.Response(200, json=earth)
        assert params == fixture["metadata"]["params"]
        return httpx2.Response(200, json=fixture["response"])

    client = httpx2.Client
    transport = httpx2.MockTransport(respond)
    monkeypatch.setattr(
        horizons.httpx2,
        "Client",
        lambda **kwargs: client(transport=transport, **kwargs),
    )
    states = horizons.get_voyager_1_states()
    assert len(states) == 2
    assert states[0].epoch_utc == datetime(2026, 10, 19, tzinfo=UTC)
    assert states[0].x_km == -4.814738849405165e9
    assert states[1].epoch_utc == datetime(2026, 10, 19, 1, tzinfo=UTC)
    monkeypatch.setattr(
        horizons, "current_voyager_1_params", lambda now: VOYAGER_1_SAMPLE_PARAMS
    )
    before = datetime.now(UTC)
    result = horizons.get_current_voyager_1_state()
    after = datetime.now(UTC)
    assert result.state == states[-1]
    assert before <= result.retrieved_at_utc <= after
    assert result.retrieved_at_utc != result.state.epoch_utc
    assert result.spacecraft == "Voyager 1"
    assert result.source == "NASA/JPL Horizons"
    assert result.origin == "Sun"
    assert result.frame == "ICRF"
    assert result.time_scale == "UTC"
    assert result.position_unit == "km"
    assert result.velocity_unit == "km/s"
    assert result.correction == "geometric"
    assert result.earth_origin == "Earth center"
    assert result.earth_distance_km == 5.0
    assert result.one_way_light_time_seconds == 5.0 / 299792.458
    assert result.round_trip_light_time_seconds == 10.0 / 299792.458
    assert result.light_time_method == "geometric approximation"


def test_retrieval_time_is_captured_before_parsing(monkeypatch, horizons_fixture):
    received_at = datetime(2026, 11, 26, 5, 0, tzinfo=UTC)
    clock = [received_at - timedelta(seconds=10)]

    class Clock(datetime):
        @classmethod
        def now(cls, tz=None):
            return clock[0]

    def respond(request):
        clock[0] = received_at
        if dict(request.url.params)["CENTER"] == "'500@399'":
            earth = dict(horizons_fixture["response"])
            earth["result"] = earth_test_report(horizons_fixture)
            return httpx2.Response(200, json=earth)
        return httpx2.Response(200, json=horizons_fixture["response"])

    parse = horizons.parse_voyager_1_report

    def parse_later(report):
        clock[0] = received_at + timedelta(minutes=1)
        return parse(report)

    client = httpx2.Client
    transport = httpx2.MockTransport(respond)
    monkeypatch.setattr(horizons, "datetime", Clock)
    monkeypatch.setattr(
        horizons.httpx2,
        "Client",
        lambda **kwargs: client(transport=transport, **kwargs),
    )
    monkeypatch.setattr(
        horizons, "current_voyager_1_params", lambda now: VOYAGER_1_SAMPLE_PARAMS
    )
    monkeypatch.setattr(horizons, "parse_voyager_1_report", parse_later)

    result = horizons.get_current_voyager_1_state()
    assert result.retrieved_at_utc == received_at
    assert clock[0] > result.retrieved_at_utc


def test_current_query_rounds_down_and_respects_supported_interval():
    params = horizons.current_voyager_1_params(
        datetime(2026, 11, 26, 0, 24, tzinfo=UTC)
    )
    assert params["START_TIME"] == "'2026-11-25 23:00'"
    assert params["STOP_TIME"] == "'2026-11-26 00:00'"
    assert params["TIME_TYPE"] == "'UT'"
    assert VOYAGER_1_SAMPLE_PARAMS["START_TIME"] == "'2026-10-19 00:00'"
    offset_now = datetime(2026, 11, 25, 19, 24, tzinfo=timezone(-timedelta(hours=5)))
    assert horizons.current_voyager_1_params(offset_now) == params
    earth_params = {
        **params,
        "CENTER": horizons.VOYAGER_1_EARTH_PARAMS["CENTER"],
    }
    assert earth_params["CENTER"] == "'500@399'"

    for now in (
        datetime(1981, 1, 1, tzinfo=UTC),
        datetime(2100, 1, 1, tzinfo=UTC),
    ):
        with pytest.raises(ValueError, match="outside the supported"):
            horizons.current_voyager_1_params(now)
    with pytest.raises(ValueError, match="timezone-aware"):
        horizons.current_voyager_1_params(datetime(2026, 11, 26))


def test_future_epochs_are_rejected(monkeypatch):
    epoch = (datetime.now(UTC) + timedelta(days=1)).strftime("%Y-%b-%d %H:%M:%S.%f")
    row = f"2462502.5, A.D. {epoch}, 1, 2, 3, 4, 5, 6,"
    monkeypatch.setattr(
        horizons,
        "fetch_voyager_1",
        lambda params: (f"$$SOE\n{row}\n$$EOE", datetime.now(UTC)),
    )
    with pytest.raises(horizons.HorizonsResponseError, match="in the future"):
        horizons.get_voyager_1_states()

    with pytest.raises(ValueError, match="requires UT epochs"):
        horizons.get_voyager_1_states({**VOYAGER_1_SAMPLE_PARAMS, "TIME_TYPE": "'TDB'"})


@pytest.mark.parametrize(
    ("parameter", "value"),
    [
        ("COMMAND", "'499'"),
        ("CENTER", "'500@399'"),
        ("REF_SYSTEM", "'J2000'"),
        ("OUT_UNITS", "'AU-D'"),
        ("VEC_CORR", "'LT'"),
    ],
)
def test_incompatible_query_parameters_are_rejected(parameter, value):
    with pytest.raises(ValueError, match="Voyager 1 query parameter"):
        horizons.get_voyager_1_states({**VOYAGER_1_SAMPLE_PARAMS, parameter: value})


def test_voyager_2_query_and_report_conventions(horizons_fixture):
    params = {
        **horizons.VOYAGER_2_SAMPLE_PARAMS,
        "START_TIME": "'2026-11-25 23:00'",
        "STOP_TIME": "'2026-11-26 00:00'",
    }
    horizons.validate_spacecraft_params("voyager-2", params)
    report = horizons_fixture["response"]["result"]
    report = report.replace(
        "Voyager 1 (spacecraft) (-31)",
        "Voyager 2 (spacecraft) (-32)",
    )
    horizons.validate_spacecraft_report("voyager-2", report)


def test_live_captured_voyager_2_numeric_values():
    fixture_path = (
        Path(__file__).parents[1]
        / "fixtures"
        / "horizons"
        / "voyager_2_sun_earth_vectors_2026-11-29.json"
    )
    fixture = json.loads(fixture_path.read_text(encoding="utf-8"))
    sun_rows = extract_ephemeris_rows(fixture["sun_result"])
    earth_rows = extract_ephemeris_rows(fixture["earth_result"])
    sun = parse_ephemeris_row(sun_rows[0])
    earth = parse_ephemeris_row(earth_rows[0])

    assert sun.x_km == pytest.approx(5.988927310035634e9)
    assert sun.y_km == pytest.approx(-9.158133778498764e9)
    assert sun.z_km == pytest.approx(-1.865977401138702e10)
    assert earth.x_km == pytest.approx(5.929828400531108e9)
    assert earth.y_km == pytest.approx(-9.282208220139919e9)
    assert earth.z_km == pytest.approx(-1.871355718769775e10)


def test_voyager_2_default_query(monkeypatch):
    seen = []

    def fetch(params):
        seen.append(params)
        return "$$SOE\n$$EOE", datetime.now(UTC)

    monkeypatch.setattr(horizons, "fetch_voyager_1", fetch)

    with pytest.raises(horizons.HorizonsResponseError):
        horizons.get_voyager_2_states()

    assert seen == [horizons.VOYAGER_2_SAMPLE_PARAMS]


def test_invalid_current_spacecraft_id_makes_no_request(monkeypatch):
    def fail(params):
        raise AssertionError("an HTTP request was attempted")

    monkeypatch.setattr(horizons, "fetch_voyager_1", fail)

    with pytest.raises(ValueError, match="Unsupported spacecraft ID"):
        horizons.get_current_spacecraft_state(
            cast("Literal['voyager-1', 'voyager-2']", "invalid")
        )


def test_current_state_cache_hit(monkeypatch):
    calls = 0

    def fetch(spacecraft_id):
        nonlocal calls
        calls += 1
        return cache_test_response()

    monkeypatch.setattr(horizons, "_fetch_current_spacecraft_state", fetch)

    first = horizons.get_current_spacecraft_state("voyager-1")
    second = horizons.get_current_spacecraft_state("voyager-1")

    assert calls == 1
    assert first == second
    assert first is not second
    assert second.cache_status == "current"
    assert second.cache_expires_at_utc is not None


def test_expired_cache_uses_bounded_stale_fallback(monkeypatch):
    monkeypatch.setenv("VOYAGER_CACHE_TTL_SECONDS", "0")
    monkeypatch.setenv("VOYAGER_CACHE_MAX_STALE_SECONDS", "3600")
    calls = 0

    def fetch(spacecraft_id):
        nonlocal calls
        calls += 1
        if calls == 1:
            return cache_test_response()
        raise horizons.HorizonsResponseError("refresh failed")

    monkeypatch.setattr(horizons, "_fetch_current_spacecraft_state", fetch)

    current = horizons.get_current_spacecraft_state("voyager-1")
    stale = horizons.get_current_spacecraft_state("voyager-1")

    assert stale.cache_status == "stale"
    assert stale.state == current.state


def test_expired_cache_without_stale_budget_returns_error(monkeypatch):
    monkeypatch.setenv("VOYAGER_CACHE_TTL_SECONDS", "0")
    monkeypatch.setenv("VOYAGER_CACHE_MAX_STALE_SECONDS", "0")
    calls = 0

    def fetch(spacecraft_id):
        nonlocal calls
        calls += 1
        if calls == 1:
            return cache_test_response()
        raise horizons.HorizonsResponseError("refresh failed")

    monkeypatch.setattr(horizons, "_fetch_current_spacecraft_state", fetch)

    horizons.get_current_spacecraft_state("voyager-1")
    with pytest.raises(horizons.HorizonsResponseError, match="refresh failed"):
        horizons.get_current_spacecraft_state("voyager-1")


@pytest.mark.parametrize("value", ["inf", "-inf", "nan", "-1", "1e100"])
def test_cache_settings_reject_invalid_values(monkeypatch, value):
    monkeypatch.setenv("VOYAGER_CACHE_TTL_SECONDS", value)

    assert cache_setting("VOYAGER_CACHE_TTL_SECONDS", 300) == 300


def test_cache_returns_isolated_responses(monkeypatch):
    monkeypatch.setattr(
        horizons,
        "_fetch_current_spacecraft_state",
        lambda spacecraft_id: cache_test_response(),
    )

    first = horizons.get_current_spacecraft_state("voyager-1")
    first.state.x_km = 999
    first.earth_distance_km = 999

    second = horizons.get_current_spacecraft_state("voyager-1")

    assert second.state.x_km == 3
    assert second.earth_distance_km == 5


def test_cache_keys_isolate_spacecraft(monkeypatch):
    calls = []

    def fetch(spacecraft_id):
        calls.append(spacecraft_id)
        response = cache_test_response()
        return response.model_copy(
            update={
                "spacecraft": (
                    "Voyager 1" if spacecraft_id == "voyager-1" else "Voyager 2"
                )
            }
        )

    monkeypatch.setattr(horizons, "_fetch_current_spacecraft_state", fetch)

    voyager_1 = horizons.get_current_spacecraft_state("voyager-1")
    voyager_2 = horizons.get_current_spacecraft_state("voyager-2")
    horizons.get_current_spacecraft_state("voyager-1")
    horizons.get_current_spacecraft_state("voyager-2")

    assert calls == ["voyager-1", "voyager-2"]
    assert voyager_1.spacecraft == "Voyager 1"
    assert voyager_2.spacecraft == "Voyager 2"


def test_concurrent_refresh_is_single_flight(monkeypatch):
    calls = 0

    def fetch(spacecraft_id):
        nonlocal calls
        calls += 1
        time.sleep(0.05)
        return cache_test_response()

    monkeypatch.setattr(horizons, "_fetch_current_spacecraft_state", fetch)

    with ThreadPoolExecutor(max_workers=4) as executor:
        responses = list(
            executor.map(
                lambda _: horizons.get_current_spacecraft_state("voyager-1"),
                range(4),
            )
        )

    assert calls == 1
    assert len({response.cache_expires_at_utc for response in responses}) == 1


@pytest.mark.parametrize(
    ("old", "new"),
    [
        ("Voyager 1 (spacecraft) (-31)", "Earth (399)"),
        ("Sun (10)", "Earth (399)"),
        ("Reference frame : ICRF", "Reference frame : J2000"),
        ("Output units    : KM-S", "Output units    : AU-D"),
        (
            "Output type     : GEOMETRIC cartesian states",
            "Output type     : ASTROMETRIC",
        ),
    ],
)
def test_report_conventions_are_validated(horizons_fixture, old, new):
    report = horizons_fixture["response"]["result"].replace(old, new)
    with pytest.raises(horizons.HorizonsResponseError, match="unexpected"):
        horizons.validate_voyager_1_report(report)


@pytest.mark.parametrize(
    ("old", "new"),
    [
        ("Voyager 1 (spacecraft) (-31)", "Earth (399)"),
        ("Earth (399)", "Sun (10)"),
        ("Reference frame : ICRF", "Reference frame : J2000"),
        ("Output units    : KM-S", "Output units    : AU-D"),
        (
            "Output type     : GEOMETRIC cartesian states",
            "Output type     : ASTROMETRIC",
        ),
    ],
)
def test_earth_report_conventions_are_validated(horizons_fixture, old, new):
    report = earth_test_report(horizons_fixture).replace(old, new)
    with pytest.raises(horizons.HorizonsResponseError, match="unexpected Earth"):
        horizons.validate_voyager_1_earth_report(report)


def test_earth_and_sun_epochs_must_match(monkeypatch, horizons_fixture):
    sun_report = horizons_fixture["response"]["result"]
    earth_report = earth_test_report(horizons_fixture).replace(
        "2026-Oct-19 01:00:00.0000",
        "2026-Oct-19 02:00:00.0000",
    )

    def fetch(params):
        if params["CENTER"] == "'500@399'":
            return earth_report, datetime.now(UTC)
        return sun_report, datetime.now(UTC)

    monkeypatch.setattr(horizons, "fetch_voyager_1", fetch)
    monkeypatch.setattr(
        horizons,
        "current_voyager_1_params",
        lambda now: VOYAGER_1_SAMPLE_PARAMS,
    )

    with pytest.raises(
        horizons.HorizonsResponseError,
        match="unexpected Earth-relative epochs",
    ):
        horizons.get_current_voyager_1_state()


def test_current_query_rejects_unexpected_epochs(monkeypatch):
    monkeypatch.setattr(
        horizons, "current_voyager_1_params", lambda now: VOYAGER_1_SAMPLE_PARAMS
    )
    monkeypatch.setattr(
        horizons, "fetch_voyager_1", lambda params: ("report", datetime.now(UTC))
    )
    monkeypatch.setattr(horizons, "parse_voyager_1_report", lambda report: [])
    with pytest.raises(
        horizons.HorizonsResponseError, match="unexpected current-time epochs"
    ):
        horizons.get_current_voyager_1_state()


@pytest.mark.parametrize(
    ("row", "error"),
    [
        ("", "Expected 8 ephemeris fields"),
        ("2461332.5, A.D. 2026-Oct-19 00:00:00.0000, 1", "Expected 8"),
        ("2461332.5, invalid, 1, 2, 3, 4, 5, 6,", "does not match format"),
        (
            "2461332.5, A.D. 2026-Oct-19 00:00:00.0000, invalid, 2, 3, 4, 5, 6,",
            "could not convert string to float",
        ),
        (
            "2461332.5, A.D. 2026-Oct-19 00:00:00.0000, nan, 2, 3, 4, 5, 6,",
            "finite number",
        ),
        ("inf, A.D. 2026-Oct-19 00:00:00.0000, 1, 2, 3, 4, 5, 6,", "finite number"),
    ],
)
def test_invalid_rows_are_rejected(row, error):
    with pytest.raises(ValueError, match=error):
        parse_ephemeris_row(row)


@pytest.mark.parametrize(
    ("report", "error"),
    [
        ("", "missing ephemeris table markers"),
        ("$$EOE\n$$SOE", "markers are out of order"),
        ("$$SOE\n$$EOE", "table is empty"),
    ],
)
def test_invalid_tables_are_rejected(report, error):
    with pytest.raises(ValueError, match=error):
        extract_ephemeris_rows(report)


@pytest.mark.parametrize(
    ("payload", "error"),
    [
        ({"error": "invalid query"}, "Horizons error: invalid query"),
        ([], "invalid response envelope"),
        ({"result": "no ephemeris"}, "did not return an ephemeris table"),
    ],
)
def test_invalid_response_is_rejected(monkeypatch, payload, error):
    client = httpx2.Client
    transport = httpx2.MockTransport(lambda request: httpx2.Response(200, json=payload))
    monkeypatch.setattr(
        horizons.httpx2,
        "Client",
        lambda **kwargs: client(transport=transport, **kwargs),
    )

    with pytest.raises(horizons.HorizonsResponseError, match=error):
        horizons.fetch_voyager_1()


@pytest.mark.parametrize(
    ("response", "error", "message"),
    [
        (
            httpx2.Response(200, text="not JSON"),
            horizons.HorizonsResponseError,
            "invalid JSON",
        ),
        (httpx2.Response(503), httpx2.HTTPStatusError, "503"),
    ],
)
def test_http_and_json_errors_are_reported(monkeypatch, response, error, message):
    client = httpx2.Client
    transport = httpx2.MockTransport(lambda request: response)
    monkeypatch.setattr(
        horizons.httpx2,
        "Client",
        lambda **kwargs: client(transport=transport, **kwargs),
    )

    with pytest.raises(error, match=message):
        horizons.fetch_voyager_1()


def test_timeout_is_reported(monkeypatch):
    client = httpx2.Client

    def timeout(request):
        raise httpx2.ReadTimeout("Horizons timed out", request=request)

    transport = httpx2.MockTransport(timeout)
    monkeypatch.setattr(
        horizons.httpx2,
        "Client",
        lambda **kwargs: client(transport=transport, **kwargs),
    )

    with pytest.raises(httpx2.ReadTimeout, match="Horizons timed out"):
        horizons.fetch_voyager_1()


@pytest.mark.parametrize(
    "report",
    ["$$SOE\n$$EOE", "$$SOE\ninvalid,row\n$$EOE"],
)
def test_service_reports_malformed_ephemeris(monkeypatch, report):
    monkeypatch.setattr(
        horizons, "fetch_voyager_1", lambda params: (report, datetime.now(UTC))
    )
    with pytest.raises(
        horizons.HorizonsResponseError, match="malformed ephemeris data"
    ) as exc:
        horizons.get_voyager_1_states()
    assert isinstance(exc.value.__cause__, ValueError)


def test_connection_error_is_reported(monkeypatch):
    client = httpx2.Client

    def fail(request):
        raise httpx2.ConnectError("Horizons unavailable", request=request)

    transport = httpx2.MockTransport(fail)
    monkeypatch.setattr(
        horizons.httpx2,
        "Client",
        lambda **kwargs: client(transport=transport, **kwargs),
    )
    with pytest.raises(httpx2.ConnectError, match="Horizons unavailable"):
        horizons.get_current_voyager_1_state()
