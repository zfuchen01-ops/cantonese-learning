from functools import wraps
from flask import request, jsonify, g
from utils.jwt_util import decode_token, get_user_id_from_token


def jwt_required(f):
    @wraps(f)
    def decorated(*args, **kwargs):
        auth_header = request.headers.get("Authorization", "")
        if not auth_header.startswith("Bearer "):
            return jsonify(code=401, message="未登录或Token已过期"), 401
        token = auth_header[7:]
        try:
            user_id = get_user_id_from_token(token)
            g.current_user_id = user_id
        except Exception:
            return jsonify(code=401, message="Token无效或已过期"), 401
        return f(*args, **kwargs)

    return decorated


def jwt_optional(f):
    @wraps(f)
    def decorated(*args, **kwargs):
        auth_header = request.headers.get("Authorization", "")
        g.current_user_id = None
        if auth_header.startswith("Bearer "):
            token = auth_header[7:]
            try:
                g.current_user_id = get_user_id_from_token(token)
            except Exception:
                pass
        return f(*args, **kwargs)

    return decorated
