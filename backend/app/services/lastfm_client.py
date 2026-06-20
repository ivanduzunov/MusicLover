from typing import Any, Optional

import requests
from flask import current_app


class LastFmClient:
    def __init__(self) -> None:
        self.base_url = current_app.config["LASTFM_API_BASE_URL"]
        self.api_key = current_app.config["LASTFM_API_KEY"]

    def _request(self, method_name: str, params: dict[str, Any]) -> dict[str, Any]:
        if not self.api_key:
            raise RuntimeError("LASTFM_API_KEY is not configured")

        query = {
            "method": method_name,
            "api_key": self.api_key,
            "format": "json",
            **params,
        }
        response = requests.get(self.base_url, params=query, timeout=15)
        response.raise_for_status()
        return response.json()

    def search_artists(self, query: str, limit: int = 20) -> list[dict[str, Any]]:
        data = self._request("artist.search", {"artist": query, "limit": limit})
        raw_artists = data.get("results", {}).get("artistmatches", {}).get("artist", [])

        if isinstance(raw_artists, dict):
            raw_artists = [raw_artists]

        artists: list[dict[str, Any]] = []
        for item in raw_artists:
            images = item.get("image", [])
            image_url = ""
            if images:
                image_url = images[-1].get("#text", "")

            artists.append(
                {
                    "name": item.get("name"),
                    "lastfm_mbid": item.get("mbid") or None,
                    "setlistfm_mbid": item.get("mbid") or None,
                    "url": item.get("url"),
                    "listeners": item.get("listeners"),
                    "image_url": image_url or None,
                }
            )

        return artists

    def get_top_albums(self, artist: str, mbid: Optional[str] = None, limit: int = 20) -> list[dict[str, Any]]:
        params: dict[str, Any] = {"limit": limit}
        if mbid:
            params["mbid"] = mbid
        else:
            params["artist"] = artist

        data = self._request("artist.getTopAlbums", params)
        raw_albums = data.get("topalbums", {}).get("album", [])
        if isinstance(raw_albums, dict):
            raw_albums = [raw_albums]

        albums: list[dict[str, Any]] = []
        for album in raw_albums:
            images = album.get("image", [])
            image_url = ""
            if images:
                image_url = images[-1].get("#text", "")

            albums.append(
                {
                    "name": album.get("name"),
                    "playcount": album.get("playcount"),
                    "url": album.get("url"),
                    "image_url": image_url or None,
                    "artist": (album.get("artist") or {}).get("name"),
                }
            )

        return albums

    def get_top_tracks(self, artist: str, mbid: Optional[str] = None, limit: int = 20) -> list[dict[str, Any]]:
        params: dict[str, Any] = {"limit": limit}
        if mbid:
            params["mbid"] = mbid
        else:
            params["artist"] = artist

        data = self._request("artist.getTopTracks", params)
        raw_tracks = data.get("toptracks", {}).get("track", [])
        if isinstance(raw_tracks, dict):
            raw_tracks = [raw_tracks]

        tracks: list[dict[str, Any]] = []
        for track in raw_tracks:
            images = track.get("image", [])
            image_url = ""
            if images:
                image_url = images[-1].get("#text", "")

            tracks.append(
                {
                    "name": track.get("name"),
                    "playcount": track.get("playcount"),
                    "listeners": track.get("listeners"),
                    "url": track.get("url"),
                    "image_url": image_url or None,
                    "artist": (track.get("artist") or {}).get("name"),
                }
            )

        return tracks
