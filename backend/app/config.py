import os


class Config:
    SECRET_KEY = os.getenv("SECRET_KEY", "dev-secret-key")
    JWT_SECRET_KEY = os.getenv("JWT_SECRET_KEY", "dev-jwt-secret")
    SQLALCHEMY_DATABASE_URI = os.getenv(
        "DATABASE_URL", "postgresql+psycopg2://postgres:postgres@localhost:5432/musiclover"
    )
    SQLALCHEMY_TRACK_MODIFICATIONS = False

    LASTFM_API_KEY = os.getenv("LASTFM_API_KEY", "")
    LASTFM_SHARED_SECRET = os.getenv("LASTFM_SHARED_SECRET", "")
    LASTFM_API_BASE_URL = os.getenv("LASTFM_API_BASE_URL", "https://ws.audioscrobbler.com/2.0/")

    SETLISTFM_API_KEY = os.getenv("SETLISTFM_API_KEY", "")
    SETLISTFM_API_BASE_URL = os.getenv("SETLISTFM_API_BASE_URL", "https://api.setlist.fm/rest/1.0")
    SETLISTFM_ACCEPT_LANGUAGE = os.getenv("SETLISTFM_ACCEPT_LANGUAGE", "en")
