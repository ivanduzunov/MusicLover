from unittest.mock import patch

import requests

from app.extensions import db
from app.models import UserArtist


class DummyResponse:
    def __init__(self, status_code):
        self.status_code = status_code


def make_request_exception(status_code=None):
    if status_code is None:
        return requests.RequestException("network")
    return requests.RequestException(response=DummyResponse(status_code))


def test_artist_search_requires_query(client, auth_headers):
    response = client.get("/api/artists/search", headers=auth_headers)

    assert response.status_code == 400
    assert response.get_json()["message"] == "Query parameter 'q' is required"


def test_artist_search_success(client, auth_headers):
    with patch("app.api.artists.LastFmClient.search_artists", return_value=[{"name": "Muse"}]) as mock_search:
        response = client.get("/api/artists/search?q=Muse&limit=5", headers=auth_headers)

    assert response.status_code == 200
    assert response.get_json()["items"] == [{"name": "Muse"}]
    mock_search.assert_called_once_with("Muse", limit=5)


def test_artist_search_handles_upstream_errors(client, auth_headers):
    with patch("app.api.artists.LastFmClient.search_artists", side_effect=RuntimeError("missing key")):
        runtime_resp = client.get("/api/artists/search?q=test", headers=auth_headers)

    with patch("app.api.artists.LastFmClient.search_artists", side_effect=requests.RequestException("boom")):
        req_resp = client.get("/api/artists/search?q=test", headers=auth_headers)

    assert runtime_resp.status_code == 500
    assert runtime_resp.get_json()["message"] == "missing key"
    assert req_resp.status_code == 502
    assert req_resp.get_json()["message"] == "Failed to fetch data from Last.fm"


def test_top_albums_and_tracks_validate_required_params(client, auth_headers):
    albums = client.get("/api/artists/top-albums", headers=auth_headers)
    tracks = client.get("/api/artists/top-tracks", headers=auth_headers)

    assert albums.status_code == 400
    assert tracks.status_code == 400


def test_my_artists_empty_list(client, auth_headers):
    response = client.get("/api/my-artists", headers=auth_headers)

    assert response.status_code == 200
    assert response.get_json()["items"] == []


def test_my_artists_add_duplicate_and_list(client, auth_headers):
    payload = {
        "artist_name": "Radiohead",
        "lastfm_mbid": "mbid-a",
        "setlistfm_mbid": "mbid-b",
        "image_url": "http://img",
        "listeners": "100",
    }

    created = client.post("/api/my-artists", json=payload, headers=auth_headers)
    duplicate = client.post("/api/my-artists", json=payload, headers=auth_headers)
    listing = client.get("/api/my-artists", headers=auth_headers)

    assert created.status_code == 201
    assert duplicate.status_code == 409
    assert listing.status_code == 200
    assert len(listing.get_json()["items"]) == 1


def test_my_artists_add_missing_name(client, auth_headers):
    response = client.post("/api/my-artists", json={"artist_name": "   "}, headers=auth_headers)

    assert response.status_code == 400
    assert response.get_json()["message"] == "artist_name is required"


def test_my_artists_delete_success_and_not_found(client, auth_headers, app):
    create_resp = client.post("/api/my-artists", json={"artist_name": "Blur"}, headers=auth_headers)
    artist_id = create_resp.get_json()["id"]

    deleted = client.delete(f"/api/my-artists/{artist_id}", headers=auth_headers)
    missing = client.delete(f"/api/my-artists/{artist_id}", headers=auth_headers)

    assert deleted.status_code == 200
    assert deleted.get_json()["message"] == "Deleted"
    assert missing.status_code == 404

    with app.app_context():
        assert UserArtist.query.get(artist_id) is None


def test_my_artist_albums_paths(client, auth_headers):
    missing = client.get("/api/my-artists/999/albums", headers=auth_headers)
    assert missing.status_code == 404

    created = client.post("/api/my-artists", json={"artist_name": "Muse", "lastfm_mbid": "m1"}, headers=auth_headers)
    artist_id = created.get_json()["id"]

    with patch("app.api.artists.LastFmClient.get_top_albums", return_value=[{"name": "Origin"}]):
        ok = client.get(f"/api/my-artists/{artist_id}/albums", headers=auth_headers)

    with patch("app.api.artists.LastFmClient.get_top_albums", side_effect=RuntimeError("invalid key")):
        runtime_err = client.get(f"/api/my-artists/{artist_id}/albums", headers=auth_headers)

    with patch("app.api.artists.LastFmClient.get_top_albums", side_effect=requests.RequestException("down")):
        upstream_err = client.get(f"/api/my-artists/{artist_id}/albums", headers=auth_headers)

    assert ok.status_code == 200
    assert ok.get_json()["items"] == [{"name": "Origin"}]
    assert runtime_err.status_code == 500
    assert upstream_err.status_code == 502


def test_my_artist_setlists_paths_and_edge_statuses(client, auth_headers):
    created = client.post(
        "/api/my-artists",
        json={"artist_name": "Muse", "setlistfm_mbid": "s1", "lastfm_mbid": "l1"},
        headers=auth_headers,
    )
    artist_id = created.get_json()["id"]

    with patch("app.api.artists.SetlistFmClient.get_latest_setlists", return_value=[{"id": "1"}]):
        ok = client.get(f"/api/my-artists/{artist_id}/setlists", headers=auth_headers)

    with patch("app.api.artists.SetlistFmClient.get_latest_setlists", side_effect=RuntimeError("bad key")):
        runtime_err = client.get(f"/api/my-artists/{artist_id}/setlists", headers=auth_headers)

    with patch(
        "app.api.artists.SetlistFmClient.get_latest_setlists",
        side_effect=make_request_exception(404),
    ):
        status_404 = client.get(f"/api/my-artists/{artist_id}/setlists", headers=auth_headers)

    with patch(
        "app.api.artists.SetlistFmClient.get_latest_setlists",
        side_effect=make_request_exception(500),
    ):
        status_500 = client.get(f"/api/my-artists/{artist_id}/setlists", headers=auth_headers)

    with patch(
        "app.api.artists.SetlistFmClient.get_latest_setlists",
        side_effect=make_request_exception(),
    ):
        no_status = client.get(f"/api/my-artists/{artist_id}/setlists", headers=auth_headers)

    assert ok.status_code == 200
    assert ok.get_json()["items"] == [{"id": "1"}]
    assert runtime_err.status_code == 500
    assert status_404.status_code == 200
    assert status_404.get_json()["items"] == []
    assert status_500.status_code == 502
    assert "status 500" in status_500.get_json()["message"]
    assert no_status.status_code == 502


def test_my_artist_setlists_not_found_artist(client, auth_headers):
    response = client.get("/api/my-artists/12345/setlists", headers=auth_headers)
    assert response.status_code == 404


def test_my_artists_is_user_scoped(client, app):
    alice_reg = client.post(
        "/api/auth/register",
        json={"username": "alice", "email": "alice@example.com", "password": "pw"},
    )
    bob_reg = client.post(
        "/api/auth/register",
        json={"username": "bob", "email": "bob@example.com", "password": "pw"},
    )
    alice_headers = {"Authorization": f"Bearer {alice_reg.get_json()['access_token']}"}
    bob_headers = {"Authorization": f"Bearer {bob_reg.get_json()['access_token']}"}

    created = client.post("/api/my-artists", json={"artist_name": "Nirvana"}, headers=alice_headers)
    artist_id = created.get_json()["id"]

    # Bob cannot delete Alice's artist record.
    bob_delete = client.delete(f"/api/my-artists/{artist_id}", headers=bob_headers)
    alice_list = client.get("/api/my-artists", headers=alice_headers)

    assert bob_delete.status_code == 404
    assert len(alice_list.get_json()["items"]) == 1

    with app.app_context():
        assert UserArtist.query.count() == 1
