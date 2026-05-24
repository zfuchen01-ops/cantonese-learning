import enum
from datetime import datetime, timezone
from . import db


class UserFavorite(db.Model):
    __tablename__ = "user_favorites"

    id = db.Column(db.BigInteger, primary_key=True, autoincrement=True)
    user_id = db.Column(db.BigInteger, db.ForeignKey("users.id"), nullable=False)
    favorite_type = db.Column(
        db.Enum("course", "vocabulary", name="favorite_type_enum"), nullable=False
    )
    target_id = db.Column(db.BigInteger, nullable=False)
    created_at = db.Column(db.DateTime, default=lambda: datetime.now(timezone.utc))

    user = db.relationship("User", back_populates="favorites")
    course = db.relationship("Course", back_populates="favorites",
                             primaryjoin="and_(UserFavorite.target_id==Course.id, "
                                         "UserFavorite.favorite_type=='course')",
                             foreign_keys=[target_id], viewonly=True, lazy="joined")
    vocabulary = db.relationship("Vocabulary", back_populates="favorites",
                                 primaryjoin="and_(UserFavorite.target_id==Vocabulary.id, "
                                             "UserFavorite.favorite_type=='vocabulary')",
                                 foreign_keys=[target_id], viewonly=True, lazy="joined")


class UserProgress(db.Model):
    __tablename__ = "user_progress"

    id = db.Column(db.BigInteger, primary_key=True, autoincrement=True)
    user_id = db.Column(db.BigInteger, db.ForeignKey("users.id"), nullable=False)
    course_id = db.Column(db.BigInteger, db.ForeignKey("courses.id"), nullable=False)
    progress_percent = db.Column(db.Numeric(5, 2), default=0)
    completed_lessons = db.Column(db.Integer, default=0)
    last_position = db.Column(db.Numeric(10, 3), default=0)
    status = db.Column(
        db.Enum("not_started", "in_progress", "completed", name="progress_status_enum"),
        default="not_started",
    )
    updated_at = db.Column(
        db.DateTime,
        default=lambda: datetime.now(timezone.utc),
        onupdate=lambda: datetime.now(timezone.utc),
    )

    user = db.relationship("User", back_populates="progress")
    course = db.relationship("Course", back_populates="progress", lazy="joined")


class UserVocabulary(db.Model):
    __tablename__ = "user_vocabulary"

    id = db.Column(db.BigInteger, primary_key=True, autoincrement=True)
    user_id = db.Column(db.BigInteger, db.ForeignKey("users.id"), nullable=False)
    vocabulary_id = db.Column(db.BigInteger, db.ForeignKey("vocabulary.id"), nullable=False)
    is_mastered = db.Column(db.Boolean, default=False)
    review_count = db.Column(db.Integer, default=0)
    last_reviewed_at = db.Column(db.DateTime, nullable=True)

    user = db.relationship("User", back_populates="vocabularies")
    vocabulary = db.relationship("Vocabulary", back_populates="user_vocabularies", lazy="joined")


class LoginLog(db.Model):
    __tablename__ = "login_logs"

    id = db.Column(db.BigInteger, primary_key=True, autoincrement=True)
    user_id = db.Column(db.BigInteger, db.ForeignKey("users.id"), nullable=True)
    login_type = db.Column(
        db.Enum("password", "sms", name="login_type_enum"), nullable=False
    )
    ip_address = db.Column(db.String(45), nullable=True)
    created_at = db.Column(db.DateTime, default=lambda: datetime.now(timezone.utc))
