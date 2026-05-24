import jwt
from datetime import datetime, timedelta, timezone
from config import Config


def create_token(user_id: int, expires_hours: int | None = None) -> str:
    if expires_hours is None:
        expires_hours = Config.JWT_EXPIRATION_HOURS
    payload = {
        "sub": str(user_id),
        "iat": datetime.now(timezone.utc),
        "exp": datetime.now(timezone.utc) + timedelta(hours=expires_hours),
    }
    return jwt.encode(payload, Config.JWT_SECRET, algorithm="HS256")


def create_refresh_token(user_id: int) -> str:
    return create_token(user_id, expires_hours=Config.JWT_REFRESH_DAYS * 24)


def decode_token(token: str) -> dict:
    return jwt.decode(token, Config.JWT_SECRET, algorithms=["HS256"])


def get_user_id_from_token(token: str) -> int:
    payload = decode_token(token)
    return int(payload["sub"])
