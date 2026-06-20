from flask import request
from flask_jwt_extended import get_jwt_identity, jwt_required
from flask_restx import Namespace, Resource, fields
import requests

from ..extensions import db
from ..models import UserArtist
from ..services.lastfm_client import LastFmClient
from ..services.setlistfm_client import SetlistFmClient


artists_ns = Namespace("artists", description="Artist search and music data")
my_artists_ns = Namespace("my-artists", description="User-saved artists")

artist_save_model = my_artists_ns.model(
    "SaveArtistInput",
    {
        "artist_name": fields.String(required=True),
        "lastfm_mbid": fields.String(required=False),
        "setlistfm_mbid": fields.String(required=False),
        "image_url": fields.String(required=False),
        "listeners": fields.String(required=False),
    },
)


@artists_ns.route("/search")
class ArtistSearchResource(Resource):
    @jwt_required()
    def get(self):
        query = (request.args.get("q") or "").strip()
        limit = int(request.args.get("limit") or 20)
        if not query:
            return {"message": "Query parameter 'q' is required"}, 400

        client = LastFmClient()
        try:
            artists = client.search_artists(query, limit=limit)
        except RuntimeError as exc:
            return {"message": str(exc)}, 500
        except requests.RequestException:
            return {"message": "Failed to fetch data from Last.fm"}, 502

        return {"items": artists}, 200


@artists_ns.route("/top-albums")
class TopAlbumsResource(Resource):
    @jwt_required()
    def get(self):
        artist_name = (request.args.get("artist") or "").strip()
        mbid = (request.args.get("mbid") or "").strip() or None
        limit = int(request.args.get("limit") or 20)

        if not artist_name and not mbid:
            return {"message": "Either 'artist' or 'mbid' query parameter is required"}, 400

        client = LastFmClient()
        try:
            albums = client.get_top_albums(artist_name, mbid=mbid, limit=limit)
        except RuntimeError as exc:
            return {"message": str(exc)}, 500
        except requests.RequestException:
            return {"message": "Failed to fetch top albums from Last.fm"}, 502

        return {"items": albums}, 200


@artists_ns.route("/top-tracks")
class TopTracksResource(Resource):
    @jwt_required()
    def get(self):
        artist_name = (request.args.get("artist") or "").strip()
        mbid = (request.args.get("mbid") or "").strip() or None
        limit = int(request.args.get("limit") or 20)

        if not artist_name and not mbid:
            return {"message": "Either 'artist' or 'mbid' query parameter is required"}, 400

        client = LastFmClient()
        try:
            tracks = client.get_top_tracks(artist_name, mbid=mbid, limit=limit)
        except RuntimeError as exc:
            return {"message": str(exc)}, 500
        except requests.RequestException:
            return {"message": "Failed to fetch top tracks from Last.fm"}, 502

        return {"items": tracks}, 200


@my_artists_ns.route("")
class MyArtistsResource(Resource):
    @jwt_required()
    def get(self):
        user_id = int(get_jwt_identity())
        rows = (
            UserArtist.query.filter_by(user_id=user_id)
            .order_by(UserArtist.created_at.desc())
            .all()
        )

        items = [
            {
                "id": row.id,
                "artist_name": row.artist_name,
                "lastfm_mbid": row.lastfm_mbid,
                "setlistfm_mbid": row.setlistfm_mbid,
                "image_url": row.image_url,
                "listeners": row.listeners,
                "created_at": row.created_at.isoformat(),
            }
            for row in rows
        ]

        return {"items": items}, 200

    @jwt_required()
    @my_artists_ns.expect(artist_save_model)
    def post(self):
        user_id = int(get_jwt_identity())
        payload = request.get_json() or {}

        artist_name = (payload.get("artist_name") or "").strip()
        lastfm_mbid = (payload.get("lastfm_mbid") or "").strip() or None
        setlistfm_mbid = (payload.get("setlistfm_mbid") or "").strip() or None

        if not artist_name:
            return {"message": "artist_name is required"}, 400

        existing = UserArtist.query.filter_by(user_id=user_id, artist_name=artist_name).first()
        if existing:
            return {"message": "Artist already added to your list"}, 409

        row = UserArtist(
            user_id=user_id,
            artist_name=artist_name,
            lastfm_mbid=lastfm_mbid,
            setlistfm_mbid=setlistfm_mbid,
            image_url=(payload.get("image_url") or None),
            listeners=(payload.get("listeners") or None),
        )
        db.session.add(row)
        db.session.commit()

        return {
            "id": row.id,
            "artist_name": row.artist_name,
            "lastfm_mbid": row.lastfm_mbid,
            "setlistfm_mbid": row.setlistfm_mbid,
            "image_url": row.image_url,
            "listeners": row.listeners,
            "created_at": row.created_at.isoformat(),
        }, 201


@my_artists_ns.route("/<int:artist_id>")
class MyArtistDeleteResource(Resource):
    @jwt_required()
    def delete(self, artist_id: int):
        user_id = int(get_jwt_identity())
        row = UserArtist.query.filter_by(user_id=user_id, id=artist_id).first()
        if row is None:
            return {"message": "Artist not found"}, 404

        db.session.delete(row)
        db.session.commit()
        return {"message": "Deleted"}, 200


@my_artists_ns.route("/<int:artist_id>/albums")
class MyArtistAlbumsResource(Resource):
    @jwt_required()
    def get(self, artist_id: int):
        user_id = int(get_jwt_identity())
        row = UserArtist.query.filter_by(user_id=user_id, id=artist_id).first()
        if row is None:
            return {"message": "Artist not found"}, 404

        client = LastFmClient()
        try:
            albums = client.get_top_albums(row.artist_name, mbid=row.lastfm_mbid, limit=20)
        except RuntimeError as exc:
            return {"message": str(exc)}, 500
        except requests.RequestException:
            return {"message": "Failed to fetch top albums from Last.fm"}, 502

        return {"artist": row.artist_name, "items": albums}, 200


@my_artists_ns.route("/<int:artist_id>/setlists")
class MyArtistSetlistsResource(Resource):
    @jwt_required()
    def get(self, artist_id: int):
        user_id = int(get_jwt_identity())
        row = UserArtist.query.filter_by(user_id=user_id, id=artist_id).first()
        if row is None:
            return {"message": "Artist not found"}, 404

        mbid = row.setlistfm_mbid or row.lastfm_mbid

        client = SetlistFmClient()
        try:
            setlists = client.get_latest_setlists(mbid=mbid, artist_name=row.artist_name, limit=20)
        except RuntimeError as exc:
            return {"message": str(exc)}, 500
        except requests.RequestException as exc:
            status_code = exc.response.status_code if exc.response is not None else None
            if status_code == 404:
                return {"artist": row.artist_name, "items": []}, 200
            if status_code:
                return {"message": f"Failed to fetch setlists from setlist.fm (status {status_code})"}, 502
            return {"message": "Failed to fetch setlists from setlist.fm"}, 502

        return {"artist": row.artist_name, "items": setlists}, 200
