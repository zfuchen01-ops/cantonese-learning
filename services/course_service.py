from models import db
from models.course import Course, CourseTag, Tag, CourseLesson, Subtitle
from models.favorite import UserFavorite, UserProgress
from models.vocabulary import Vocabulary
from sqlalchemy import or_


class CourseService:
    PAGE_SIZE = 8

    @staticmethod
    def get_courses(page=1, difficulty=None, accent=None, tag=None):
        query = Course.query.filter_by(status="published", deleted_at=None)

        if difficulty:
            query = query.filter_by(difficulty=difficulty)
        if accent:
            query = query.filter_by(accent=accent)
        if tag:
            query = query.join(Course.tags).join(CourseTag.tag).filter(
                Tag.name == tag
            )

        query = query.order_by(Course.created_at.desc())
        pagination = query.paginate(page=page, per_page=CourseService.PAGE_SIZE, error_out=False)
        return pagination.items, pagination.pages, pagination.total

    @staticmethod
    def get_course_detail(course_id: int) -> Course | None:
        return Course.query.filter_by(id=course_id, deleted_at=None).first()

    @staticmethod
    def get_lessons(course_id: int):
        return (
            CourseLesson.query.filter_by(course_id=course_id)
            .order_by(CourseLesson.sort_order)
            .all()
        )

    @staticmethod
    def get_subtitles(lesson_id: int):
        return (
            Subtitle.query.filter_by(lesson_id=lesson_id)
            .order_by(Subtitle.sort_order)
            .all()
        )

    @staticmethod
    def get_vocabulary(course_id: int):
        return Vocabulary.query.filter_by(course_id=course_id).all()

    @staticmethod
    def search(keyword: str, search_type: str = "all", page: int = 1):
        results = {"courses": [], "vocabulary": [], "pages": 1, "total": 0}

        if search_type in ("all", "course"):
            course_query = Course.query.filter(
                Course.status == "published",
                Course.deleted_at == None,
                Course.title.ilike(f"%{keyword}%"),
            )
            pagination = course_query.paginate(
                page=page, per_page=CourseService.PAGE_SIZE, error_out=False
            )
            results["courses"] = pagination.items
            results["pages"] = pagination.pages
            results["total"] += pagination.total

        if search_type in ("all", "vocabulary"):
            vocab_query = Vocabulary.query.filter(
                or_(
                    Vocabulary.word.ilike(f"%{keyword}%"),
                    Vocabulary.translation.ilike(f"%{keyword}%"),
                    Vocabulary.jyutping.ilike(f"%{keyword}%"),
                )
            )
            pagination = vocab_query.paginate(
                page=page, per_page=CourseService.PAGE_SIZE, error_out=False
            )
            results["vocabulary"] = pagination.items
            results["pages"] = max(results["pages"], pagination.pages)
            results["total"] += pagination.total

        return results

    @staticmethod
    def get_all_tags():
        return Tag.query.all()
