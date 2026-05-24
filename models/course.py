import enum
from datetime import datetime, timezone
from . import db


class Course(db.Model):
    __tablename__ = "courses"

    id = db.Column(db.BigInteger, primary_key=True, autoincrement=True)
    title = db.Column(db.String(200), nullable=False)
    description = db.Column(db.Text, nullable=True)
    cover_url = db.Column(db.String(500), nullable=True)
    video_url = db.Column(db.String(500), nullable=True)
    duration = db.Column(db.Integer, default=0)
    difficulty = db.Column(
        db.Enum("beginner", "intermediate", "advanced", name="difficulty_enum"),
        nullable=False,
    )
    accent = db.Column(
        db.Enum("guangzhou", "hongkong", "macau", name="course_accent_enum"),
        nullable=False,
    )
    instructor = db.Column(db.String(50), nullable=True)
    view_count = db.Column(db.Integer, default=0)
    rating = db.Column(db.Numeric(2, 1), default=0.0)
    lesson_count = db.Column(db.Integer, default=0)
    episode_number = db.Column(db.Integer, nullable=True)
    status = db.Column(
        db.Enum("draft", "published", "archived", name="status_enum"),
        default="draft",
    )
    created_at = db.Column(db.DateTime, default=lambda: datetime.now(timezone.utc))
    updated_at = db.Column(
        db.DateTime,
        default=lambda: datetime.now(timezone.utc),
        onupdate=lambda: datetime.now(timezone.utc),
    )
    deleted_at = db.Column(db.DateTime, nullable=True)

    tags = db.relationship("CourseTag", back_populates="course", lazy="joined")
    lessons = db.relationship("CourseLesson", back_populates="course", lazy="dynamic")
    vocabularies = db.relationship("Vocabulary", back_populates="course", lazy="dynamic")
    favorites = db.relationship("UserFavorite", back_populates="course", lazy="dynamic",
                                primaryjoin="and_(Course.id==UserFavorite.target_id, "
                                            "UserFavorite.favorite_type=='course')")
    progress = db.relationship("UserProgress", back_populates="course", lazy="dynamic")


class CourseLesson(db.Model):
    __tablename__ = "course_lessons"

    id = db.Column(db.BigInteger, primary_key=True, autoincrement=True)
    course_id = db.Column(db.BigInteger, db.ForeignKey("courses.id"), nullable=False)
    title = db.Column(db.String(200), nullable=True)
    sort_order = db.Column(db.Integer, default=0)
    duration = db.Column(db.Integer, default=0)

    course = db.relationship("Course", back_populates="lessons")
    subtitles = db.relationship("Subtitle", back_populates="lesson", lazy="dynamic",
                                order_by="Subtitle.sort_order")


class Subtitle(db.Model):
    __tablename__ = "subtitles"

    id = db.Column(db.BigInteger, primary_key=True, autoincrement=True)
    lesson_id = db.Column(db.BigInteger, db.ForeignKey("course_lessons.id"), nullable=False)
    start_time = db.Column(db.Numeric(10, 3), default=0)
    end_time = db.Column(db.Numeric(10, 3), default=0)
    cantonese_text = db.Column(db.String(500), nullable=True)
    jyutping = db.Column(db.String(500), nullable=True)
    translation = db.Column(db.String(500), nullable=True)
    sort_order = db.Column(db.Integer, default=0)

    lesson = db.relationship("CourseLesson", back_populates="subtitles")


class Tag(db.Model):
    __tablename__ = "tags"

    id = db.Column(db.BigInteger, primary_key=True, autoincrement=True)
    name = db.Column(db.String(30), unique=True, nullable=False)
    color_class = db.Column(db.String(30), nullable=True)

    courses = db.relationship("CourseTag", back_populates="tag", lazy="dynamic")
    vocabularies = db.relationship("Vocabulary", back_populates="category_tag", lazy="dynamic")


class CourseTag(db.Model):
    __tablename__ = "course_tags"

    id = db.Column(db.BigInteger, primary_key=True, autoincrement=True)
    course_id = db.Column(db.BigInteger, db.ForeignKey("courses.id"), nullable=False)
    tag_id = db.Column(db.BigInteger, db.ForeignKey("tags.id"), nullable=False)

    course = db.relationship("Course", back_populates="tags")
    tag = db.relationship("Tag", back_populates="courses")
