from flask import Blueprint, request, jsonify, g
from services.course_service import CourseService
from services.user_service import UserService
from middlewares.jwt_middleware import jwt_optional

course_bp = Blueprint("course", __name__)


@course_bp.route("/api/courses", methods=["GET"])
@jwt_optional
def list_courses():
    page = request.args.get("page", 1, type=int)
    difficulty = request.args.get("difficulty")
    accent = request.args.get("accent")
    tag = request.args.get("tag")

    courses, pages, total = CourseService.get_courses(
        page=page, difficulty=difficulty, accent=accent, tag=tag
    )

    data = []
    for c in courses:
        data.append({
            "id": c.id,
            "title": c.title,
            "cover_url": c.cover_url,
            "duration": c.duration,
            "difficulty": c.difficulty,
            "episode_number": c.episode_number,
            "view_count": c.view_count,
            "rating": float(c.rating),
            "created_at": c.created_at.strftime("%Y-%m-%d") if c.created_at else "",
            "tags": [{"name": ct.tag.name, "color_class": ct.tag.color_class}
                     for ct in c.tags if ct.tag],
        })

    tags = [{"name": t.name, "color_class": t.color_class}
            for t in CourseService.get_all_tags()]

    return jsonify(code=0, data={
        "courses": data, "tags": tags, "page": page,
        "pages": pages, "total": total,
    })


@course_bp.route("/api/courses/<int:course_id>", methods=["GET"])
@jwt_optional
def course_detail(course_id):
    c = CourseService.get_course_detail(course_id)
    if not c:
        return jsonify(code=404, message="课程不存在"), 404

    lessons = CourseService.get_lessons(course_id)
    vocab = CourseService.get_vocabulary(course_id)

    data = {
        "id": c.id,
        "title": c.title,
        "description": c.description,
        "cover_url": c.cover_url,
        "video_url": c.video_url,
        "duration": c.duration,
        "difficulty": c.difficulty,
        "accent": c.accent,
        "instructor": c.instructor,
        "view_count": c.view_count,
        "rating": float(c.rating),
        "lesson_count": c.lesson_count,
        "episode_number": c.episode_number,
        "created_at": c.created_at.strftime("%Y-%m-%d") if c.created_at else "",
        "tags": [{"name": ct.tag.name, "color_class": ct.tag.color_class}
                 for ct in c.tags if ct.tag],
        "lessons": [{"id": l.id, "title": l.title, "sort_order": l.sort_order,
                     "duration": l.duration} for l in lessons],
        "vocabulary": [{"id": v.id, "word": v.word, "jyutping": v.jyutping,
                        "translation": v.translation, "difficulty": v.difficulty,
                        "example_sentence": v.example_sentence}
                       for v in vocab],
    }

    if g.get("current_user_id"):
        data["is_favorited"] = UserService.is_favorited(
            g.current_user_id, "course", course_id
        )
        for v in data["vocabulary"]:
            v["is_favorited"] = UserService.is_favorited(
                g.current_user_id, "vocabulary", v["id"]
            )

    return jsonify(code=0, data=data)


@course_bp.route("/api/lessons/<int:lesson_id>/subtitles", methods=["GET"])
def lesson_subtitles(lesson_id):
    subtitles = CourseService.get_subtitles(lesson_id)
    data = [{"id": s.id, "start_time": float(s.start_time), "end_time": float(s.end_time),
             "cantonese_text": s.cantonese_text, "jyutping": s.jyutping,
             "translation": s.translation, "sort_order": s.sort_order}
            for s in subtitles]
    return jsonify(code=0, data=data)
