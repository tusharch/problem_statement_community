from flask import (
    Blueprint,
    abort,
    flash,
    redirect,
    render_template,
    request,
    url_for,
)
from flask_login import current_user, login_required
from sqlalchemy import func

from app.extensions import db
from app.forms import CommentForm, ConnectionRequestForm, ProblemForm
from app.models import (
    Comment,
    Connection,
    Problem,
    ProblemAttachment,
    ProblemReaction,
    User,
    get_connection,
)
from app.utils import save_upload, upload_url
from flask import current_app

problems_bp = Blueprint("problems", __name__, url_prefix="/problems")


@problems_bp.route("/")
def list_redirect():
    return redirect(url_for("search.search", tab="problems"))


def _require_subscriber(action_label="do that"):
    if not current_user.is_authenticated:
        return redirect(url_for("auth.login", next=request.url))
    if not current_user.is_subscriber:
        flash(f"Subscribe to {action_label}.", "warning")
        return redirect(url_for("billing.pricing"))
    return None


@problems_bp.route("/new", methods=["GET", "POST"])
@login_required
def new_problem():
    gate = _require_subscriber("post problems")
    if gate:
        return gate

    form = ProblemForm()
    if form.validate_on_submit():
        problem = Problem(
            title=form.title.data.strip(),
            domain=form.domain.data.strip(),
            body=form.body.data.strip(),
            pain_level=form.pain_level.data,
            tags=(form.tags.data or "").strip(),
            author=current_user,
        )
        db.session.add(problem)
        db.session.flush()

        for f in form.attachments.data or []:
            if f and f.filename:
                stored = save_upload(
                    f,
                    f"problems/{problem.id}",
                    {"jpg", "jpeg", "png", "gif", "webp", "pdf"},
                )
                if stored:
                    db.session.add(
                        ProblemAttachment(
                            problem=problem,
                            filename=stored,
                            original_name=f.filename,
                        )
                    )
        db.session.commit()
        flash("Problem published.", "success")
        return redirect(url_for("problems.detail", problem_id=problem.id))

    return render_template("problems/new.html", form=form)


@problems_bp.route("/<int:problem_id>")
def detail(problem_id):
    problem = db.session.get(Problem, problem_id) or abort(404)
    comment_form = CommentForm()
    connect_form = ConnectionRequestForm()
    comments = problem.comments.all()
    attachments = [
        {
            "url": upload_url(f"problems/{problem.id}", a.filename),
            "name": a.original_name,
        }
        for a in problem.attachments.all()
    ]

    connection = None
    if current_user.is_authenticated and current_user.id != problem.author_id:
        connection = get_connection(current_user.id, problem.author_id)

    can_comment = False
    comment_blocked = None
    if not current_user.is_authenticated:
        comment_blocked = "Sign in to comment."
    elif not current_user.is_subscriber:
        limit = current_app.config["FREE_COMMENT_LIMIT"]
        if current_user.comment_count() >= limit:
            comment_blocked = f"Free limit: {limit} comments. Subscribe for unlimited."
        else:
            can_comment = True
    else:
        can_comment = True

    return render_template(
        "problems/detail.html",
        problem=problem,
        comments=comments,
        attachments=attachments,
        comment_form=comment_form,
        connect_form=connect_form,
        connection=connection,
        can_comment=can_comment,
        comment_blocked=comment_blocked,
        user_reaction=problem.user_reaction(current_user),
        is_author=current_user.is_authenticated
        and current_user.id == problem.author_id,
    )


@problems_bp.route("/<int:problem_id>/comment", methods=["POST"])
@login_required
def add_comment(problem_id):
    problem = db.session.get(Problem, problem_id) or abort(404)
    form = CommentForm()
    if not form.validate_on_submit():
        flash("Invalid comment.", "error")
        return redirect(url_for("problems.detail", problem_id=problem_id))

    if not current_user.is_subscriber:
        limit = current_app.config["FREE_COMMENT_LIMIT"]
        if current_user.comment_count() >= limit:
            flash("Comment limit reached. Subscribe to continue.", "warning")
            return redirect(url_for("billing.pricing"))

    db.session.add(
        Comment(
            problem=problem,
            author=current_user,
            body=form.body.data.strip(),
        )
    )
    db.session.commit()
    flash("Comment posted.", "success")
    return redirect(url_for("problems.detail", problem_id=problem_id))


@problems_bp.route("/<int:problem_id>/react/<int:value>", methods=["POST"])
@login_required
def react(problem_id, value):
    if value not in (1, -1):
        abort(400)
    problem = db.session.get(Problem, problem_id) or abort(404)
    existing = ProblemReaction.query.filter_by(
        problem_id=problem.id, user_id=current_user.id
    ).first()
    if existing:
        if existing.value == value:
            db.session.delete(existing)
        else:
            existing.value = value
    else:
        db.session.add(
            ProblemReaction(problem=problem, user=current_user, value=value)
        )
    db.session.commit()
    return redirect(url_for("problems.detail", problem_id=problem_id))


@problems_bp.route("/<int:problem_id>/connect", methods=["POST"])
@login_required
def connect_from_problem(problem_id):
    gate = _require_subscriber("send connection requests")
    if gate:
        return gate

    problem = db.session.get(Problem, problem_id) or abort(404)
    author = problem.author
    if author.id == current_user.id:
        flash("Cannot connect with yourself.", "error")
        return redirect(url_for("problems.detail", problem_id=problem_id))

    if get_connection(current_user.id, author.id):
        flash("Connection already exists.", "info")
        return redirect(url_for("problems.detail", problem_id=problem_id))

    form = ConnectionRequestForm()
    msg = ""
    if form.validate_on_submit():
        msg = (form.message.data or "").strip()

    db.session.add(
        Connection(
            requester=current_user,
            recipient=author,
            problem=problem,
            message=msg or f"Interested after reading: {problem.title[:80]}",
        )
    )
    db.session.commit()
    flash("Connection request sent.", "success")
    return redirect(url_for("problems.detail", problem_id=problem_id))
