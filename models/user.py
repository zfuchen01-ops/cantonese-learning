import enum
from datetime import datetime, timezone
from . import db


class User(db.Model):
    __tablename__ = "users"

    id = db.Column(db.BigInteger, primary_key=True, autoincrement=True)
    username = db.Column(db.String(50), unique=True, nullable=False)
    phone = db.Column(db.String(20), unique=True, nullable=True)
    password_hash = db.Column(db.String(255), nullable=True)
    nickname = db.Column(db.String(50), nullable=True)
    avatar_url = db.Column(db.String(500), nullable=True)
    bio = db.Column(db.String(200), nullable=True)
    accent_preference = db.Column(
        db.Enum("guangzhou", "hongkong", "macau", name="accent_enum"),
        default="guangzhou",
    )
    consecutive_days = db.Column(db.Integer, default=0)
    total_study_days = db.Column(db.Integer, default=0)
    created_at = db.Column(db.DateTime, default=lambda: datetime.now(timezone.utc))
    updated_at = db.Column(
        db.DateTime,
        default=lambda: datetime.now(timezone.utc),
        onupdate=lambda: datetime.now(timezone.utc),
    )
    deleted_at = db.Column(db.DateTime, nullable=True)

    favorites = db.relationship("UserFavorite", back_populates="user", lazy="dynamic")
    progress = db.relationship("UserProgress", back_populates="user", lazy="dynamic")
    vocabularies = db.relationship("UserVocabulary", back_populates="user", lazy="dynamic")
