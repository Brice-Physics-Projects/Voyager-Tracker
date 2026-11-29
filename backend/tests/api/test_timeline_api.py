def test_timeline_route(client):
    response = client.get("/api/timeline")

    assert response.status_code == 200
    assert response.json()["source"] == "NASA Voyager Mission Timeline"
    assert len(response.json()["items"]) == 10


def test_timeline_route_filters(client):
    response = client.get("/api/timeline?spacecraft_id=voyager-1")

    assert response.status_code == 200
    assert all(
        item["spacecraft"] in ("Voyager 1", "Both") for item in response.json()["items"]
    )


def test_timeline_route_rejects_invalid_filter(client):
    response = client.get("/api/timeline?spacecraft_id=voyager-3")

    assert response.status_code == 422
