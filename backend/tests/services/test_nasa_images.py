import httpx2
import pytest

from voyager_tracker.services import nasa_images


@pytest.fixture(autouse=True)
def clear_image_cache():
    nasa_images.clear_image_cache()
    yield
    nasa_images.clear_image_cache()


def nasa_payload():
    return {
        "collection": {
            "metadata": {"total_hits": 286},
            "items": [
                {
                    "href": "https://images-assets.nasa.gov/image/PIA17464/collection.json",
                    "data": [
                        {
                            "nasa_id": "PIA17464",
                            "title": "Voyager 1 Launch 1977",
                            "description": "A launch photograph.",
                            "date_created": "2013-09-19T21:57:28Z",
                            "center": "JPL",
                            "secondary_creator": "NASA/KSC",
                            "media_type": "image",
                        }
                    ],
                    "links": [
                        {
                            "href": "https://images-assets.nasa.gov/image/PIA17464/PIA17464~thumb.jpg",
                            "rel": "preview",
                            "render": "image",
                        },
                        {
                            "href": "https://images-assets.nasa.gov/image/PIA17464/PIA17464~large.jpg",
                            "rel": "alternate",
                            "render": "image",
                        },
                    ],
                }
            ],
        }
    }


def test_nasa_image_search_normalizes_response(monkeypatch):
    def respond(request):
        assert dict(request.url.params)["q"] == "Voyager 1"
        assert dict(request.url.params)["media_type"] == "image"
        return httpx2.Response(200, json=nasa_payload())

    client = httpx2.Client
    transport = httpx2.MockTransport(respond)
    monkeypatch.setattr(
        nasa_images.httpx2,
        "Client",
        lambda **kwargs: client(transport=transport, **kwargs),
    )

    result = nasa_images.search_voyager_images("voyager-1", page=1, page_size=12)

    assert result.total_hits == 286
    assert result.items[0].nasa_id == "PIA17464"
    assert result.items[0].credit == "NASA/KSC"
    assert result.items[0].thumbnail_url is not None
    assert result.items[0].thumbnail_url.endswith("~thumb.jpg")
    assert result.items[0].image_url.endswith("~large.jpg")


def test_nasa_image_cache_hit(monkeypatch):
    calls = 0

    def respond(request):
        nonlocal calls
        calls += 1
        return httpx2.Response(200, json=nasa_payload())

    client = httpx2.Client
    transport = httpx2.MockTransport(respond)
    monkeypatch.setattr(
        nasa_images.httpx2,
        "Client",
        lambda **kwargs: client(transport=transport, **kwargs),
    )

    first = nasa_images.search_voyager_images("voyager-1")
    second = nasa_images.search_voyager_images("voyager-1")

    assert calls == 1
    assert first == second
    assert first is not second


@pytest.mark.parametrize(
    ("payload", "error"),
    [
        ([], "invalid response"),
        ({"collection": {}}, "invalid items"),
        (
            {"collection": {"metadata": {"total_hits": "unknown"}, "items": []}},
            "invalid result count",
        ),
    ],
)
def test_malformed_nasa_responses(monkeypatch, payload, error):
    client = httpx2.Client
    transport = httpx2.MockTransport(lambda request: httpx2.Response(200, json=payload))
    monkeypatch.setattr(
        nasa_images.httpx2,
        "Client",
        lambda **kwargs: client(transport=transport, **kwargs),
    )

    with pytest.raises(nasa_images.NASAImageResponseError, match=error):
        nasa_images.search_voyager_images("voyager-1")
