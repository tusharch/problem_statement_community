import os

from flask import Flask, send_from_directory

from app.config import Config
from app.extensions import csrf, db, login_manager
from app.models import (  # noqa: F401
    Comment,
    Connection,
    Message,
    Problem,
    ProblemAttachment,
    ProblemReaction,
    User,
)


def create_app(config_class=Config):
    app = Flask(__name__)
    app.config.from_object(config_class)

    os.makedirs(app.config["UPLOAD_FOLDER"], exist_ok=True)

    db.init_app(app)
    csrf.init_app(app)
    login_manager.init_app(app)

    with app.app_context():
        db.create_all()

    @app.route("/uploads/<path:subpath>")
    def uploaded_file(subpath):
        directory = app.config["UPLOAD_FOLDER"]
        return send_from_directory(directory, subpath)

    from app.routes.auth import auth_bp
    from app.routes.billing import billing_bp
    from app.routes.inbox import inbox_bp
    from app.routes.main import main_bp
    from app.routes.problems import problems_bp
    from app.routes.search import search_bp

    app.register_blueprint(auth_bp)
    app.register_blueprint(main_bp)
    app.register_blueprint(problems_bp)
    app.register_blueprint(billing_bp)
    app.register_blueprint(search_bp)
    app.register_blueprint(inbox_bp)

    return app
