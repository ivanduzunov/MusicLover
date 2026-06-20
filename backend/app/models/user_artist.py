from datetime import datetime

from ..extensions import db


class UserArtist(db.Model):
    __tablename__ = "user_artists"

    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey("users.id", ondelete="CASCADE"), nullable=False)
    artist_name = db.Column(db.String(255), nullable=False)
    lastfm_mbid = db.Column(db.String(64), nullable=True)
    setlistfm_mbid = db.Column(db.String(64), nullable=True)
    image_url = db.Column(db.String(500), nullable=True)
    listeners = db.Column(db.String(64), nullable=True)
    created_at = db.Column(db.DateTime, nullable=False, default=datetime.utcnow)

    user = db.relationship("User", back_populates="artists")

    __table_args__ = (
        db.UniqueConstraint("user_id", "artist_name", name="uq_user_artist_name"),
    )
