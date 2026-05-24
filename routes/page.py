from flask import Blueprint, render_template, redirect, url_for, g, request
from services.course_service import CourseService
from services.user_service import UserService
from middlewares.jwt_middleware import jwt_optional

page_bp = Blueprint("page", __name__)


@page_bp.route("/")
@jwt_optional
def index():
    return render_template("index.html")


@page_bp.route("/login")
def login_page():
    return render_template("login.html")


@page_bp.route("/search")
def search_page():
    return render_template("search.html")


@page_bp.route("/courses/<int:course_id>")
@jwt_optional
def course_detail_page(course_id):
    return render_template("detail.html", course_id=course_id)


@page_bp.route("/favorites")
def favorites_page():
    return render_template("favorites.html")


@page_bp.route("/learning-method")
def learning_page():
    return render_template("learning.html")


@page_bp.route("/profile")
def profile_page():
    return render_template("profile.html")
