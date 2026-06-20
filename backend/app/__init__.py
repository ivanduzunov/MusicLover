from flask import Flask
from flask_cors import CORS
from flask_restx import Api

from .config import Config
from .extensions import db, jwt, migrate
from .api.auth import auth_ns
from .api.artists import artists_ns, my_artists_ns


def create_app() -> Flask:
    app = Flask(__name__)
    app.config.from_object(Config)
    CORS(app, resources={r"/api/*": {"origins": "*"}})

    db.init_app(app)
    migrate.init_app(app, db)
    jwt.init_app(app)

    api = Api(
        app,
        version="1.0",
        title="MusicLover API",
        description="Flask-RESTX backend for Last.fm and setlist.fm music data",
        doc="/docs",
        authorizations={
            "Bearer": {
                "type": "apiKey",
                "in": "header",
                "name": "Authorization",
                "description": "JWT Authorization header: Bearer <token>",
            }
        },
        security="Bearer",
    )

    api.add_namespace(auth_ns, path="/api/auth")
    api.add_namespace(artists_ns, path="/api/artists")
    api.add_namespace(my_artists_ns, path="/api/my-artists")

    with app.app_context():
        from .models import user, user_artist  # noqa: F401

    @app.get("/health")
    def healthcheck():
        return {"status": "ok"}, 200

    return app
