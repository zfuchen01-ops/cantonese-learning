from flask import Blueprint, request, jsonify
import bcrypt
from services.auth_service import AuthService
from utils.jwt_util import create_token, create_refresh_token
from utils.validators import validate_phone, validate_username, validate_password
from models.favorite import LoginLog

auth_bp = Blueprint("auth", __name__)


@auth_bp.route("/api/auth/register", methods=["POST"])
def register():
    data = request.get_json() or {}
    username = (data.get("username") or "").strip()
    phone = (data.get("phone") or "").strip()
    password = (data.get("password") or "").strip()

    if not username:
        return jsonify(code=400, message="用户名不能为空"), 400
    if not validate_username(username):
        return jsonify(code=400, message="用户名须为3-30位字母、数字或下划线"), 400
    if not password or not validate_password(password):
        return jsonify(code=400, message="密码至少6位"), 400
    if phone and not validate_phone(phone):
        return jsonify(code=400, message="手机号格式不正确"), 400

    if AuthService.find_by_username(username):
        return jsonify(code=409, message="用户名已存在"), 409
    if phone and AuthService.find_by_phone(phone):
        return jsonify(code=409, message="手机号已注册"), 409

    password_hash = bcrypt.hashpw(password.encode(), bcrypt.gensalt()).decode()
    user = AuthService.register(username, password_hash, phone or None)

    token = create_token(user.id)
    refresh_token = create_refresh_token(user.id)
    return jsonify(code=0, message="注册成功", data={
        "token": token, "refresh_token": refresh_token, "user_id": user.id,
    })


@auth_bp.route("/api/auth/login", methods=["POST"])
def login():
    data = request.get_json() or {}
    account = (data.get("account") or "").strip()
    password = (data.get("password") or "").strip()

    if not account or not password:
        return jsonify(code=400, message="账号和密码不能为空"), 400

    user = AuthService.find_by_username(account)
    if not user and validate_phone(account):
        user = AuthService.find_by_phone(account)
    if not user:
        return jsonify(code=401, message="账号或密码错误"), 401

    if not bcrypt.checkpw(password.encode(), user.password_hash.encode()):
        return jsonify(code=401, message="账号或密码错误"), 401

    token = create_token(user.id)
    refresh_token = create_refresh_token(user.id)

    log = LoginLog(user_id=user.id, login_type="password",
                   ip_address=request.remote_addr)
    from models import db
    db.session.add(log)
    db.session.commit()

    return jsonify(code=0, message="登录成功", data={
        "token": token, "refresh_token": refresh_token, "user_id": user.id,
    })


@auth_bp.route("/api/auth/login/sms", methods=["POST"])
def sms_login():
    data = request.get_json() or {}
    phone = (data.get("phone") or "").strip()
    code = (data.get("code") or "").strip()

    if not validate_phone(phone):
        return jsonify(code=400, message="手机号格式不正确"), 400
    if code != "888888":
        return jsonify(code=400, message="验证码错误"), 400

    user = AuthService.find_by_phone(phone)
    if not user:
        return jsonify(code=401, message="手机号未注册"), 401

    token = create_token(user.id)
    refresh_token = create_refresh_token(user.id)
    return jsonify(code=0, message="登录成功", data={
        "token": token, "refresh_token": refresh_token, "user_id": user.id,
    })


@auth_bp.route("/api/auth/sms/send", methods=["POST"])
def send_sms():
    data = request.get_json() or {}
    phone = (data.get("phone") or "").strip()
    if not validate_phone(phone):
        return jsonify(code=400, message="手机号格式不正确"), 400
    # Dev mode: always "send" successfully, code is 888888
    return jsonify(code=0, message="验证码已发送(测试码: 888888)")


@auth_bp.route("/api/auth/refresh", methods=["POST"])
def refresh():
    data = request.get_json() or {}
    refresh_token = (data.get("refresh_token") or "").strip()
    if not refresh_token:
        return jsonify(code=400, message="refresh_token不能为空"), 400
    try:
        from utils.jwt_util import get_user_id_from_token
        user_id = get_user_id_from_token(refresh_token)
    except Exception:
        return jsonify(code=401, message="refresh_token无效"), 401

    user = AuthService.find_by_id(user_id)
    if not user:
        return jsonify(code=401, message="用户不存在"), 401

    new_token = create_token(user.id)
    return jsonify(code=0, message="Token已刷新", data={"token": new_token})
