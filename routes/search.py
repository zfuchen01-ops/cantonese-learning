from flask import Blueprint, request, jsonify
from services.course_service import CourseService

search_bp = Blueprint("search", __name__)


@search_bp.route("/api/search", methods=["GET"])
def search():
    keyword = request.args.get("q", "").strip()
    search_type = request.args.get("type", "all")
    page = request.args.get("page", 1, type=int)

    if not keyword:
        return jsonify(code=0, data={"courses": [], "vocabulary": [], "total": 0})

    results = CourseService.search(keyword, search_type, page)

    courses_data = [{
        "id": c.id, "title": c.title, "cover_url": c.cover_url,
        "duration": c.duration, "difficulty": c.difficulty,
        "view_count": c.view_count, "rating": float(c.rating),
        "tags": [{"name": ct.tag.name, "color_class": ct.tag.color_class}
                 for ct in c.tags if ct.tag],
    } for c in results["courses"]]

    vocab_data = [{
        "id": v.id, "word": v.word, "jyutping": v.jyutping,
        "translation": v.translation, "difficulty": v.difficulty,
        "category_tag": v.category_tag.name if v.category_tag else None,
        "color_class": v.category_tag.color_class if v.category_tag else None,
    } for v in results["vocabulary"]]

    return jsonify(code=0, data={
        "courses": courses_data, "vocabulary": vocab_data,
        "page": page, "pages": results["pages"], "total": results["total"],
    })
