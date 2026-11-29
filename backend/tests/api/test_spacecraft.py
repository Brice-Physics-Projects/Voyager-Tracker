from datetime import UTC, datetime

import httpx2
import pytest
from fastapi import HTTPException
from fastapi.testclient import TestClient

from voyager_tracker.api.spacecraft import get_spacecraft_state, get_voyager_1_state
from voyager_tracker.main import app, create_app
from voyager_tracker.schemas.spacecraft import SpacecraftResponse, SpacecraftState
from voyager_tracker.services import horizons


@pytest.fixture
def state():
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


@pytest.fixture
def response(state):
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
        earth_distance_km=299792458.0,
        one_way_light_time_seconds=1000.0,
        round_trip_light_time_seconds=2000.0,
        light_time_method="geometric approximation",
        retrieved_at_utc=datetime(2026, 10, 19, 2, tzinfo=UTC),
        cache_status="current",
        cache_expires_at_utc=datetime(2026, 10, 19, 2, 5, tzinfo=UTC),
        state=state,
    )


@pytest.fixture
def override_voyager_state(monkeypatch, response):
    monkeypatch.setitem(
        app.dependency_overrides,
        get_spacecraft_state,
        lambda spacecraft_id: response,
    )


def test_voyager_1_route(client, override_voyager_state):
    result = client.get("/api/spacecraft/voyager-1")

    assert result.status_code == 200
    assert result.json()["spacecraft"] == "Voyager 1"
    assert result.json()["state"]["distance_from_sun_km"] == 5.0
    assert result.json()["earth_origin"] == "Earth center"
    assert result.json()["earth_distance_km"] == 299792458.0
    assert result.json()["cache_status"] == "current"
    assert result.json()["cache_expires_at_utc"] is not None


def test_invalid_spacecraft_id(client):
    result = client.get("/api/spacecraft/voyager-3")

    assert result.status_code == 422


def test_voyager_2_route(client, monkeypatch, response):
    response.spacecraft = "Voyager 2"
    monkeypatch.setitem(
        app.dependency_overrides,
        get_spacecraft_state,
        lambda spacecraft_id: response,
    )
    result = client.get("/api/spacecraft/voyager-2")

    assert result.status_code == 200
    assert result.json()["spacecraft"] == "Voyager 2"


def test_combined_route_reports_partial_failure(client, monkeypatch, response):
    def get_state(spacecraft_id):
        if spacecraft_id == "voyager-1":
            return response
        raise horizons.HorizonsResponseError("Voyager 2 unavailable")

    monkeypatch.setattr(horizons, "get_current_spacecraft_state", get_state)
    result = client.get("/api/spacecraft")

    assert result.status_code == 200
    assert [item["spacecraft"] for item in result.json()["spacecraft"]] == ["Voyager 1"]
    assert result.json()["unavailable"] == [
        {"spacecraft": "Voyager 2", "detail": "invalid upstream data"}
    ]


def test_combined_route_classifies_request_error(client, monkeypatch):
    request = httpx2.Request("GET", "https://example.com")

    def fail(spacecraft_id):
        raise httpx2.ReadError("connection dropped", request=request)

    monkeypatch.setattr(horizons, "get_current_spacecraft_state", fail)
    result = client.get("/api/spacecraft")

    assert result.status_code == 200
    assert result.json()["unavailable"] == [
        {"spacecraft": "Voyager 1", "detail": "Horizons unavailable"},
        {"spacecraft": "Voyager 2", "detail": "Horizons unavailable"},
    ]


def test_spacecraft_route_is_in_docs(client):
    docs = client.get("/docs")
    openapi = client.get("/openapi.json")

    assert docs.status_code == 200
    assert openapi.status_code == 200
    assert "/api/spacecraft/{spacecraft_id}" in openapi.json()["paths"]


def test_cors_allows_configured_origin(monkeypatch):
    monkeypatch.setenv("FRONTEND_ORIGIN", "http://localhost:3000")
    test_client = TestClient(create_app())
    response = test_client.options(
        "/api/spacecraft/voyager-1",
        headers={
            "Origin": "http://localhost:3000",
            "Access-Control-Request-Method": "GET",
        },
    )

    assert response.status_code == 200
    assert response.headers["access-control-allow-origin"] == "http://localhost:3000"


def test_cors_rejects_unconfigured_origin(monkeypatch):
    monkeypatch.setenv("FRONTEND_ORIGIN", "http://localhost:3000")
    test_client = TestClient(create_app())
    response = test_client.options(
        "/api/spacecraft/voyager-1",
        headers={
            "Origin": "https://example.invalid",
            "Access-Control-Request-Method": "GET",
        },
    )

    assert "access-control-allow-origin" not in response.headers


@pytest.mark.parametrize(
    ("error", "status"),
    [
        (horizons.HorizonsResponseError("bad report"), 502),
        (ValueError("bad state"), 502),
    ],
)
def test_invalid_upstream_data_returns_controlled_error(monkeypatch, error, status):
    def fail():
        raise error

    monkeypatch.setattr(horizons, "get_current_voyager_1_state", fail)

    with pytest.raises(HTTPException) as exc:
        get_voyager_1_state()

    assert exc.value.status_code == status
    assert isinstance(exc.value.detail, str)


@pytest.mark.parametrize(
    ("error", "status"),
    [
        (
            httpx2.ReadTimeout(
                "timeout", request=httpx2.Request("GET", "https://example.com")
            ),
            504,
        ),
        (
            httpx2.ConnectError(
                "unavailable", request=httpx2.Request("GET", "https://example.com")
            ),
            503,
        ),
        (
            httpx2.HTTPStatusError(
                "bad gateway",
                request=httpx2.Request("GET", "https://example.com"),
                response=httpx2.Response(503),
            ),
            502,
        ),
    ],
)
def test_transport_errors_return_controlled_responses(monkeypatch, error, status):
    def fail():
        raise error

    monkeypatch.setattr(horizons, "get_current_voyager_1_state", fail)

    with pytest.raises(HTTPException) as exc:
        get_voyager_1_state()

    assert exc.value.status_code == status
    assert isinstance(exc.value.detail, str)
