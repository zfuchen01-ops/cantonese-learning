from models import db
from models.user import User
from models.favorite import UserFavorite, UserProgress, UserVocabulary
from models.course import Course


class UserService:
    @staticmethod
    def get_profile(user_id: int) -> User | None:
        return User.query.filter_by(id=user_id, deleted_at=None).first()

    @staticmethod
    def update_profile(user_id: int, **kwargs) -> User:
        user = User.query.filter_by(id=user_id, deleted_at=None).first()
        if not user:
            raise ValueError("用户不存在")
        for key, value in kwargs.items():
            if hasattr(user, key) and value is not None:
                setattr(user, key, value)
        db.session.commit()
        return user

    @staticmethod
    def get_stats(user_id: int) -> dict:
        user = User.query.filter_by(id=user_id, deleted_at=None).first()
        if not user:
            return {}

        fav_count = UserFavorite.query.filter_by(user_id=user_id).count()
        mastered = UserVocabulary.query.filter_by(
            user_id=user_id, is_mastered=True
        ).count()
        in_progress = UserProgress.query.filter_by(
            user_id=user_id, status="in_progress"
        ).count()
        completed = UserProgress.query.filter_by(
            user_id=user_id, status="completed"
        ).count()

        return {
            "total_study_days": user.total_study_days,
            "consecutive_days": user.consecutive_days,
            "favorite_count": fav_count,
            "mastered_vocabulary": mastered,
            "in_progress_courses": in_progress,
            "completed_courses": completed,
        }

    @staticmethod
    def get_recent_progress(user_id: int, limit=2):
        return (
            UserProgress.query.filter_by(user_id=user_id)
            .order_by(UserProgress.updated_at.desc())
            .limit(limit)
            .all()
        )

    @staticmethod
    def update_progress(user_id: int, course_id: int, last_position: float,
                        progress_percent: float, completed_lessons: int = 0):
        progress = UserProgress.query.filter_by(
            user_id=user_id, course_id=course_id
        ).first()

        if not progress:
            progress = UserProgress(
                user_id=user_id,
                course_id=course_id,
                status="in_progress",
            )
            db.session.add(progress)

        progress.last_position = last_position
        progress.progress_percent = progress_percent
        progress.completed_lessons = completed_lessons
        if progress_percent >= 100:
            progress.status = "completed"
        else:
            progress.status = "in_progress"
        db.session.commit()
        return progress

    @staticmethod
    def get_favorites(user_id, fav_type=None, page=1, per_page=8):
        query = UserFavorite.query.filter_by(user_id=user_id)
        if fav_type:
            query = query.filter_by(favorite_type=fav_type)
        query = query.order_by(UserFavorite.created_at.desc())
        pagination = query.paginate(page=page, per_page=per_page, error_out=False)
        return pagination.items, pagination.pages, pagination.total

    @staticmethod
    def add_favorite(user_id: int, fav_type: str, target_id: int) -> UserFavorite:
        existing = UserFavorite.query.filter_by(
            user_id=user_id, favorite_type=fav_type, target_id=target_id
        ).first()
        if existing:
            return existing
        fav = UserFavorite(user_id=user_id, favorite_type=fav_type, target_id=target_id)
        db.session.add(fav)
        db.session.commit()
        return fav

    @staticmethod
    def remove_favorite(fav_id: int, user_id: int) -> bool:
        fav = UserFavorite.query.filter_by(id=fav_id, user_id=user_id).first()
        if not fav:
            return False
        db.session.delete(fav)
        db.session.commit()
        return True

    @staticmethod
    def is_favorited(user_id: int, fav_type: str, target_id: int) -> bool:
        return UserFavorite.query.filter_by(
            user_id=user_id, favorite_type=fav_type, target_id=target_id
        ).first() is not None
