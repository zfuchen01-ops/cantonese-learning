import enum
from datetime import datetime, timezone
from . import db


class Vocabulary(db.Model):
    __tablename__ = "vocabulary"

    id = db.Column(db.BigInteger, primary_key=True, autoincrement=True)
    course_id = db.Column(db.BigInteger, db.ForeignKey("courses.id"), nullable=True)
    word = db.Column(db.String(100), nullable=True)
    jyutping = db.Column(db.String(200), nullable=True)
    translation = db.Column(db.String(500), nullable=True)
    difficulty = db.Column(
        db.Enum("easy", "medium", "hard", name="vocab_difficulty_enum"),
        nullable=True,
    )
    category_tag_id = db.Column(db.BigInteger, db.ForeignKey("tags.id"), nullable=True)
    example_sentence = db.Column(db.String(500), nullable=True)
    audio_url = db.Column(db.String(500), nullable=True)

    course = db.relationship("Course", back_populates="vocabularies")
    category_tag = db.relationship("Tag", back_populates="vocabularies", lazy="joined")
    user_vocabularies = db.relationship("UserVocabulary", back_populates="vocabulary", lazy="dynamic")
    favorites = db.relationship("UserFavorite", back_populates="vocabulary", lazy="dynamic",
                                primaryjoin="and_(Vocabulary.id==UserFavorite.target_id, "
                                            "UserFavorite.favorite_type=='vocabulary')")
