from unittest.mock import MagicMock

import pytest
import requests

from app.services.lastfm_client import LastFmClient
from app.services.setlistfm_client import SetlistFmClient


def make_http_error(status_code):
    response = requests.Response()
    response.status_code = status_code
    return requests.HTTPError(response=response)


def test_lastfm_request_requires_api_key(app):
    app.config["LASTFM_API_KEY"] = ""

    with app.app_context():
        client = LastFmClient()
        with pytest.raises(RuntimeError, match="LASTFM_API_KEY is not configured"):
            client._request("artist.search", {"artist": "Muse"})


def test_lastfm_search_handles_single_dict_result(app, monkeypatch):
    fake_response = {
        "results": {
            "artistmatches": {
                "artist": {
                    "name": "Muse",
                    "mbid": "muse-id",
                    "url": "http://last.fm/muse",
                    "listeners": "123",
                    "image": [{"#text": ""}],
                }
            }
        }
    }

    with app.app_context():
        client = LastFmClient()
        monkeypatch.setattr(client, "_request", lambda _m, _p: fake_response)
        items = client.search_artists("Muse", limit=1)

    assert items == [
        {
            "name": "Muse",
            "lastfm_mbid": "muse-id",
            "setlistfm_mbid": "muse-id",
            "url": "http://last.fm/muse",
            "listeners": "123",
            "image_url": None,
        }
    ]


def test_lastfm_top_albums_and_tracks_mapping(app, monkeypatch):
    albums_data = {
        "topalbums": {
            "album": {
                "name": "Black Holes",
                "playcount": "1000",
                "url": "http://album",
                "image": [{"#text": "img"}],
                "artist": {"name": "Muse"},
            }
        }
    }
    tracks_data = {
        "toptracks": {
            "track": {
                "name": "Hysteria",
                "playcount": "900",
                "listeners": "700",
                "url": "http://track",
                "image": [{"#text": "img2"}],
                "artist": {"name": "Muse"},
            }
        }
    }

    with app.app_context():
        client = LastFmClient()
        req = MagicMock(side_effect=[albums_data, tracks_data])
        monkeypatch.setattr(client, "_request", req)

        albums = client.get_top_albums("Muse", mbid="muse-id", limit=3)
        tracks = client.get_top_tracks("Muse", limit=2)

    assert albums[0]["artist"] == "Muse"
    assert tracks[0]["name"] == "Hysteria"
    assert req.call_args_list[0].args == ("artist.getTopAlbums", {"limit": 3, "mbid": "muse-id"})
    assert req.call_args_list[1].args == ("artist.getTopTracks", {"limit": 2, "artist": "Muse"})


def test_setlist_headers_and_normalization(app):
    with app.app_context():
        client = SetlistFmClient()
        headers = client._headers()

        assert headers["x-api-key"] == "test-setlist-key"
        assert client._normalize_artist_name("Muse\u00a0 ") == "Muse"

        normalized = client._normalize_setlists(
            {
                "setlist": {
                    "id": "1",
                    "eventDate": "01-01-2024",
                    "tour": {"name": "World"},
                    "url": "http://setlist",
                    "venue": {"name": "Stadium", "city": {"name": "Rome", "country": {"name": "Italy"}}},
                }
            },
            limit=1,
        )

    assert normalized == [
        {
            "id": "1",
            "event_date": "01-01-2024",
            "tour": "World",
            "url": "http://setlist",
            "venue_name": "Stadium",
            "city": "Rome",
            "country": "Italy",
        }
    ]


def test_setlist_rejects_unauthorized_responses(app, monkeypatch):
    class FakeResponse:
        def __init__(self, status_code):
            self.status_code = status_code

        def raise_for_status(self):
            return None

        def json(self):
            return {}

    with app.app_context():
        client = SetlistFmClient()

        monkeypatch.setattr(requests, "get", lambda *args, **kwargs: FakeResponse(403))
        with pytest.raises(RuntimeError, match="status 403"):
            client.get_artist_setlists("mbid")

        monkeypatch.setattr(requests, "get", lambda *args, **kwargs: FakeResponse(401))
        with pytest.raises(RuntimeError, match="status 401"):
            client.search_setlists_by_artist("Muse")


def test_get_latest_setlists_with_mbid_success(app, monkeypatch):
    with app.app_context():
        client = SetlistFmClient()
        monkeypatch.setattr(client, "get_artist_setlists", lambda mbid, page: {"setlist": [{"id": "a"}]})
        monkeypatch.setattr(client, "_normalize_setlists", lambda payload, limit=20: [{"id": "a"}])

        items = client.get_latest_setlists(mbid="m1", artist_name="Muse", limit=5)

    assert items == [{"id": "a"}]


def test_get_latest_setlists_mbid_403_runtime_falls_back_to_name(app, monkeypatch):
    with app.app_context():
        client = SetlistFmClient()

        def raise_runtime(*_args, **_kwargs):
            raise RuntimeError("status 403")

        monkeypatch.setattr(client, "get_artist_setlists", raise_runtime)
        monkeypatch.setattr(client, "search_setlists_by_artist", lambda artist_name, page: {"setlist": [{"id": "b"}]})
        monkeypatch.setattr(client, "_normalize_setlists", lambda payload, limit=20: payload["setlist"])

        items = client.get_latest_setlists(mbid="m1", artist_name="Muse")

    assert items == [{"id": "b"}]


def test_get_latest_setlists_artist_name_paths(app, monkeypatch):
    with app.app_context():
        client = SetlistFmClient()

        # Name search empty -> MBID lookup missing -> empty list.
        monkeypatch.setattr(client, "search_setlists_by_artist", lambda artist_name, page: {"setlist": []})
        monkeypatch.setattr(client, "_normalize_setlists", lambda payload, limit=20: payload.get("setlist", []))
        monkeypatch.setattr(client, "search_artist_mbid", lambda artist_name: None)

        assert client.get_latest_setlists(artist_name="Unknown") == []


def test_get_latest_setlists_artist_name_resolved_mbid_404_returns_empty(app, monkeypatch):
    with app.app_context():
        client = SetlistFmClient()

        monkeypatch.setattr(client, "search_setlists_by_artist", lambda artist_name, page: {"setlist": []})
        monkeypatch.setattr(client, "_normalize_setlists", lambda payload, limit=20: payload.get("setlist", []))
        monkeypatch.setattr(client, "search_artist_mbid", lambda artist_name: "resolved-id")

        def raise_404(*_args, **_kwargs):
            raise make_http_error(404)

        monkeypatch.setattr(client, "get_artist_setlists", raise_404)

        assert client.get_latest_setlists(artist_name="Muse") == []
