from flask import Blueprint, render_template
from sqlalchemy import func

from app.extensions import db
from app.models import Critique, Problem

main_bp = Blueprint("main", __name__)


@main_bp.route("/")
def index():
    recent = (
        Problem.query.filter_by(status="open")
        .order_by(Problem.created_at.desc())
        .limit(6)
        .all()
    )
    top_discussed = (
        db.session.query(Problem)
        .outerjoin(Critique)
        .group_by(Problem.id)
        .order_by(func.count(Critique.id).desc())
        .limit(4)
        .all()
    )
    from app.models import User

    stats = {
        "problems": Problem.query.count(),
        "critiques": Critique.query.count(),
        "members": User.query.count(),
        "subscribers": User.query.filter_by(is_subscriber=True).count(),
    }

    return render_template(
        "main/index.html",
        recent=recent,
        top_discussed=top_discussed,
        stats=stats,
    )


@main_bp.route("/about")
def about():
    return render_template("main/about.html")
