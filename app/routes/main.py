from flask import Blueprint, render_template

from app.extensions import db
from app.models import Comment, Problem, ProblemReaction, User

main_bp = Blueprint("main", __name__)


@main_bp.route("/")
def index():
    recent = Problem.query.order_by(Problem.created_at.desc()).limit(6).all()
    top_liked = sorted(
        Problem.query.order_by(Problem.created_at.desc()).limit(30).all(),
        key=lambda p: p.like_count(),
        reverse=True,
    )[:4]
    stats = {
        "problems": Problem.query.count(),
        "comments": Comment.query.count(),
        "members": User.query.count(),
        "subscribers": User.query.filter_by(is_subscriber=True).count(),
    }
    return render_template(
        "main/index.html",
        recent=recent,
        top_liked=top_liked,
        stats=stats,
    )


@main_bp.route("/about")
def about():
    return render_template("main/about.html")


@main_bp.route("/join")
def join():
    return render_template("main/join.html")
