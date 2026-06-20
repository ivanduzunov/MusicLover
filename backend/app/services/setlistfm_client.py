from typing import Any, Optional

import requests
from flask import current_app


class SetlistFmClient:
    def __init__(self) -> None:
        self.base_url = current_app.config["SETLISTFM_API_BASE_URL"]
        raw_key = (current_app.config["SETLISTFM_API_KEY"] or "").strip()
        if not raw_key or raw_key.startswith("replace-with-"):
            self.api_key = ""
        else:
            self.api_key = raw_key
        self.language = current_app.config["SETLISTFM_ACCEPT_LANGUAGE"]

    def _headers(self) -> dict[str, str]:
        headers = {
            "Accept": "application/json",
            "Accept-Language": self.language,
            "User-Agent": "MusicLover/1.0",
        }
        if self.api_key:
            headers["x-api-key"] = self.api_key
        return headers

    def _normalize_setlists(self, payload: dict[str, Any], limit: int = 20) -> list[dict[str, Any]]:
        raw_setlists = payload.get("setlist", [])
        if isinstance(raw_setlists, dict):
            raw_setlists = [raw_setlists]

        latest = raw_setlists[:limit]
        normalized: list[dict[str, Any]] = []
        for item in latest:
            venue = item.get("venue", {})
            city = venue.get("city", {})
            country = city.get("country", {})
            normalized.append(
                {
                    "id": item.get("id"),
                    "event_date": item.get("eventDate"),
                    "tour": (item.get("tour") or {}).get("name"),
                    "url": item.get("url"),
                    "venue_name": venue.get("name"),
                    "city": city.get("name"),
                    "country": country.get("name"),
                }
            )

        return normalized

    def _normalize_artist_name(self, artist_name: str) -> str:
        # Replace non-breaking spaces that sometimes come from UI text rendering.
        return artist_name.replace("\u00a0", " ").strip()

    def get_artist_setlists(self, mbid: str, page: int = 1) -> dict[str, Any]:

        response = requests.get(
            f"{self.base_url}/artist/{mbid}/setlists",
            headers=self._headers(),
            params={"p": page},
            timeout=15,
        )
        if response.status_code in (401, 403):
            raise RuntimeError(
                f"setlist.fm rejected the request (status {response.status_code}). Check if SETLISTFM_API_KEY is valid and active."
            )
        response.raise_for_status()
        return response.json()

    def search_setlists_by_artist(self, artist_name: str, page: int = 1) -> dict[str, Any]:
        artist_name = self._normalize_artist_name(artist_name)
        response = requests.get(
            f"{self.base_url}/search/setlists",
            headers=self._headers(),
            params={"artistName": artist_name, "p": page},
            timeout=15,
        )
        if response.status_code in (401, 403):
            raise RuntimeError(
                f"setlist.fm rejected the request (status {response.status_code}). Check if SETLISTFM_API_KEY is valid and active."
            )
        response.raise_for_status()
        return response.json()

    def search_artist_mbid(self, artist_name: str) -> Optional[str]:
        artist_name = self._normalize_artist_name(artist_name)
        response = requests.get(
            f"{self.base_url}/search/artists",
            headers=self._headers(),
            params={"artistName": artist_name, "p": 1},
            timeout=15,
        )
        if response.status_code in (401, 403):
            raise RuntimeError(
                f"setlist.fm rejected the request (status {response.status_code}). Check if SETLISTFM_API_KEY is valid and active."
            )
        response.raise_for_status()

        payload = response.json()
        raw_artists = payload.get("artist", [])
        if isinstance(raw_artists, dict):
            raw_artists = [raw_artists]

        if not raw_artists:
            return None

        # Prefer exact case-insensitive match; otherwise use first item.
        for item in raw_artists:
            name = (item.get("name") or "").strip().lower()
            if name == artist_name.strip().lower() and item.get("mbid"):
                return item.get("mbid")

        return raw_artists[0].get("mbid")

    def get_latest_setlists(
        self, mbid: Optional[str] = None, artist_name: Optional[str] = None, limit: int = 20
    ) -> list[dict[str, Any]]:
        normalized_name = self._normalize_artist_name(artist_name) if artist_name else None

        if mbid:
            try:
                data = self.get_artist_setlists(mbid=mbid, page=1)
                return self._normalize_setlists(data, limit=limit)
            except RuntimeError as exc:
                # Some MBIDs may be rejected by setlist.fm even when artist-name
                # search works with the same API key.
                if normalized_name and "status 403" in str(exc):
                    name_data = self.search_setlists_by_artist(artist_name=normalized_name, page=1)
                    name_items = self._normalize_setlists(name_data, limit=limit)
                    if name_items:
                        return name_items
                raise
            except requests.HTTPError as exc:
                if exc.response is not None and exc.response.status_code in (403, 404):
                    if normalized_name:
                        # 1) Try direct setlist search by artist name.
                        name_data = self.search_setlists_by_artist(artist_name=normalized_name, page=1)
                        name_items = self._normalize_setlists(name_data, limit=limit)
                        if name_items:
                            return name_items

                        # 2) Resolve MBID from setlist search and retry MBID endpoint.
                        resolved_mbid = self.search_artist_mbid(normalized_name)
                        if resolved_mbid:
                            retry_data = self.get_artist_setlists(mbid=resolved_mbid, page=1)
                            return self._normalize_setlists(retry_data, limit=limit)
                    return []
                raise

        if normalized_name:
            # 1) Try direct search by artist name first.
            name_data = self.search_setlists_by_artist(artist_name=normalized_name, page=1)
            name_items = self._normalize_setlists(name_data, limit=limit)
            if name_items:
                return name_items

            # 2) Resolve MBID and try MBID endpoint.
            resolved_mbid = self.search_artist_mbid(normalized_name)
            if not resolved_mbid:
                return []

            try:
                data = self.get_artist_setlists(mbid=resolved_mbid, page=1)
            except requests.HTTPError as exc:
                if exc.response is not None and exc.response.status_code == 404:
                    return []
                raise

            return self._normalize_setlists(data, limit=limit)

        return []
