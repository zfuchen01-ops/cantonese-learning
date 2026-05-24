from models import db
from models.user import User
from models.favorite import UserFavorite, UserProgress, UserVocabulary


class AuthService:
    @staticmethod
    def register(username: str, password_hash: str, phone: str | None = None) -> User:
        user = User(username=username, password_hash=password_hash, phone=phone)
        db.session.add(user)
        db.session.commit()
        return user

    @staticmethod
    def find_by_username(username: str) -> User | None:
        return User.query.filter_by(username=username, deleted_at=None).first()

    @staticmethod
    def find_by_phone(phone: str) -> User | None:
        return User.query.filter_by(phone=phone, deleted_at=None).first()

    @staticmethod
    def find_by_id(user_id: int) -> User | None:
        return User.query.filter_by(id=user_id, deleted_at=None).first()
