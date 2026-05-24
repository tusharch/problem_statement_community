from flask import Flask

from app.config import Config
from app.extensions import csrf, db, login_manager
from app.models import User  # noqa: F401 — register models with SQLAlchemy


def create_app(config_class=Config):
    app = Flask(__name__)
    app.config.from_object(config_class)

    db.init_app(app)
    csrf.init_app(app)
    login_manager.init_app(app)

    with app.app_context():
        db.create_all()

    from app.routes.auth import auth_bp
    from app.routes.main import main_bp
    from app.routes.problems import problems_bp
    from app.routes.billing import billing_bp

    app.register_blueprint(auth_bp)
    app.register_blueprint(main_bp)
    app.register_blueprint(problems_bp)
    app.register_blueprint(billing_bp)

    return app
