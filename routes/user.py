from flask import Blueprint, request, jsonify, g
from services.user_service import UserService
from middlewares.jwt_middleware import jwt_required

user_bp = Blueprint("user", __name__)


@user_bp.route("/api/user/profile", methods=["GET"])
@jwt_required
def get_profile():
    user = UserService.get_profile(g.current_user_id)
    if not user:
        return jsonify(code=404, message="用户不存在"), 404

    return jsonify(code=0, data={
        "id": user.id, "username": user.username,
        "phone": user.phone[:3] + "****" + user.phone[-4:] if user.phone else "",
        "nickname": user.nickname, "avatar_url": user.avatar_url,
        "bio": user.bio, "accent_preference": user.accent_preference,
    })


@user_bp.route("/api/user/profile", methods=["PUT"])
@jwt_required
def update_profile():
    data = request.get_json() or {}
    allowed = ["nickname", "avatar_url", "bio", "accent_preference"]
    updates = {k: v for k, v in data.items() if k in allowed}
    user = UserService.update_profile(g.current_user_id, **updates)
    return jsonify(code=0, message="更新成功", data={"id": user.id})


@user_bp.route("/api/user/stats", methods=["GET"])
@jwt_required
def get_stats():
    stats = UserService.get_stats(g.current_user_id)
    recent = UserService.get_recent_progress(g.current_user_id)
    recent_data = []
    for r in recent:
        recent_data.append({
            "course_id": r.course_id,
            "course_title": r.course.title if r.course else "",
            "course_cover": r.course.cover_url if r.course else "",
            "progress_percent": float(r.progress_percent),
            "completed_lessons": r.completed_lessons,
            "lesson_count": r.course.lesson_count if r.course else 0,
            "status": r.status,
        })

    return jsonify(code=0, data={"stats": stats, "recent_progress": recent_data})


@user_bp.route("/api/progress/update", methods=["POST"])
@jwt_required
def update_progress():
    data = request.get_json() or {}
    course_id = data.get("course_id")
    last_position = data.get("last_position", 0)
    progress_percent = data.get("progress_percent", 0)
    completed_lessons = data.get("completed_lessons", 0)

    if not course_id:
        return jsonify(code=400, message="course_id不能为空"), 400

    progress = UserService.update_progress(
        g.current_user_id, course_id, last_position,
        progress_percent, completed_lessons
    )
    return jsonify(code=0, message="进度已更新", data={
        "progress_percent": float(progress.progress_percent), "status": progress.status,
    })
