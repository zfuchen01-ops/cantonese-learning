from flask import Blueprint, request, jsonify, g
from services.user_service import UserService
from middlewares.jwt_middleware import jwt_required

favorite_bp = Blueprint("favorite", __name__)


@favorite_bp.route("/api/favorites", methods=["GET"])
@jwt_required
def list_favorites():
    fav_type = request.args.get("type")
    page = request.args.get("page", 1, type=int)
    items, pages, total = UserService.get_favorites(
        g.current_user_id, fav_type, page
    )

    data = []
    for fav in items:
        if fav.favorite_type == "course" and fav.course:
            c = fav.course
            data.append({
                "favorite_id": fav.id, "type": "course",
                "id": c.id, "title": c.title, "cover_url": c.cover_url,
                "duration": c.duration, "difficulty": c.difficulty,
                "view_count": c.view_count, "created_at":
                c.created_at.strftime("%Y-%m-%d") if c.created_at else "",
                "tags": [{"name": ct.tag.name, "color_class": ct.tag.color_class}
                         for ct in c.tags if ct.tag],
            })
        elif fav.favorite_type == "vocabulary" and fav.vocabulary:
            v = fav.vocabulary
            data.append({
                "favorite_id": fav.id, "type": "vocabulary",
                "id": v.id, "word": v.word, "jyutping": v.jyutping,
                "translation": v.translation, "difficulty": v.difficulty,
            })

    return jsonify(code=0, data={"favorites": data, "page": page,
                                 "pages": pages, "total": total})


@favorite_bp.route("/api/favorites", methods=["POST"])
@jwt_required
def add_favorite():
    data = request.get_json() or {}
    fav_type = data.get("type")
    target_id = data.get("target_id")
    if fav_type not in ("course", "vocabulary") or not target_id:
        return jsonify(code=400, message="参数错误"), 400

    fav = UserService.add_favorite(g.current_user_id, fav_type, int(target_id))
    return jsonify(code=0, message="收藏成功", data={"favorite_id": fav.id})


@favorite_bp.route("/api/favorites/<int:fav_id>", methods=["DELETE"])
@jwt_required
def remove_favorite(fav_id):
    ok = UserService.remove_favorite(fav_id, g.current_user_id)
    if not ok:
        return jsonify(code=404, message="收藏不存在"), 404
    return jsonify(code=0, message="已取消收藏")
