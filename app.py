from flask import Flask
from flask_migrate import Migrate
from config import Config
from models import db


def create_app():
    app = Flask(__name__)
    app.config.from_object(Config)

    db.init_app(app)
    Migrate(app, db)

    from routes.auth import auth_bp
    from routes.course import course_bp
    from routes.search import search_bp
    from routes.favorite import favorite_bp
    from routes.user import user_bp
    from routes.page import page_bp

    app.register_blueprint(auth_bp)
    app.register_blueprint(course_bp)
    app.register_blueprint(search_bp)
    app.register_blueprint(favorite_bp)
    app.register_blueprint(user_bp)
    app.register_blueprint(page_bp)

    return app


if __name__ == "__main__":
    app = create_app()
    app.run(debug=True, port=5000)
