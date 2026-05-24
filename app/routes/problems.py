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
from app.forms import CollaborateForm, CritiqueForm, ProblemFilterForm, ProblemForm
from app.models import Collaboration, Critique, Problem
from flask import current_app

problems_bp = Blueprint("problems", __name__, url_prefix="/problems")


def _require_subscriber(action_label="do that"):
    if not current_user.is_authenticated:
        return redirect(url_for("auth.login", next=request.url))
    if not current_user.is_subscriber:
        flash(f"Subscribe to {action_label}.", "warning")
        return redirect(url_for("billing.pricing"))
    return None


@problems_bp.route("/")
def list_problems():
    form = ProblemFilterForm(request.args, meta={"csrf": False})
    query = Problem.query

    if form.q.data:
        term = f"%{form.q.data.strip()}%"
        query = query.filter(
            (Problem.title.ilike(term))
            | (Problem.summary.ilike(term))
            | (Problem.body.ilike(term))
        )
    if form.tag.data:
        query = query.filter(Problem.tags.ilike(f"%{form.tag.data.strip()}%"))

    sort = form.sort.data or "newest"
    if sort == "pain":
        query = query.order_by(Problem.pain_level.desc(), Problem.created_at.desc())
    elif sort == "critiques":
        query = (
            query.outerjoin(Critique)
            .group_by(Problem.id)
            .order_by(func.count(Critique.id).desc())
        )
    else:
        query = query.order_by(Problem.created_at.desc())

    problems = query.limit(50).all()
    return render_template(
        "problems/list.html", problems=problems, form=form, sort=sort
    )


@problems_bp.route("/new", methods=["GET", "POST"])
@login_required
def new_problem():
    gate = _require_subscriber("post problem statements")
    if gate:
        return gate

    form = ProblemForm()
    if form.validate_on_submit():
        problem = Problem(
            title=form.title.data.strip(),
            summary=form.summary.data.strip(),
            body=form.body.data.strip(),
            who_has_it=form.who_has_it.data.strip(),
            pain_level=form.pain_level.data,
            tags=form.tags.data.strip() if form.tags.data else "",
            author=current_user,
        )
        db.session.add(problem)
        db.session.commit()
        flash("Problem statement published.", "success")
        return redirect(url_for("problems.detail", problem_id=problem.id))

    return render_template("problems/new.html", form=form)


@problems_bp.route("/<int:problem_id>")
def detail(problem_id):
    problem = db.session.get(Problem, problem_id) or abort(404)
    critique_form = CritiqueForm()
    collab_form = CollaborateForm()
    critiques = problem.critiques.all()
    collaborations = problem.collaborations.order_by(
        Collaboration.created_at.desc()
    ).all()
    existing_collab = None
    if current_user.is_authenticated:
        existing_collab = Collaboration.query.filter_by(
            problem_id=problem.id, user_id=current_user.id
        ).first()

    can_critique = False
    critique_blocked_reason = None
    if not current_user.is_authenticated:
        critique_blocked_reason = "Sign in to leave a structured critique."
    elif not current_user.is_subscriber:
        limit = current_app.config["FREE_CRITIQUE_LIMIT"]
        if current_user.critique_count() >= limit:
            critique_blocked_reason = (
                f"Free accounts can post {limit} critiques. Subscribe for unlimited access."
            )
        else:
            can_critique = True
    else:
        can_critique = True

    is_author = (
        current_user.is_authenticated and current_user.id == problem.author_id
    )

    return render_template(
        "problems/detail.html",
        problem=problem,
        critiques=critiques,
        collaborations=collaborations,
        critique_form=critique_form,
        collab_form=collab_form,
        existing_collab=existing_collab,
        can_critique=can_critique,
        critique_blocked_reason=critique_blocked_reason,
        is_author=is_author,
    )


@problems_bp.route("/<int:problem_id>/critique", methods=["POST"])
@login_required
def add_critique(problem_id):
    problem = db.session.get(Problem, problem_id) or abort(404)
    form = CritiqueForm()
    if not form.validate_on_submit():
        flash("Please fix the critique form errors.", "error")
        return redirect(url_for("problems.detail", problem_id=problem_id))

    if not current_user.is_subscriber:
        limit = current_app.config["FREE_CRITIQUE_LIMIT"]
        if current_user.critique_count() >= limit:
            flash(
                f"You've used your {limit} free critiques. Subscribe to continue.",
                "warning",
            )
            return redirect(url_for("billing.pricing"))

    critique = Critique(
        problem=problem,
        author=current_user,
        strength=form.strength.data.strip(),
        weakness=form.weakness.data.strip(),
        suggestion=(form.suggestion.data or "").strip(),
    )
    db.session.add(critique)
    db.session.commit()
    flash("Critique posted. Thanks for sharpening the idea.", "success")
    return redirect(url_for("problems.detail", problem_id=problem_id))


@problems_bp.route("/<int:problem_id>/collaborate", methods=["POST"])
@login_required
def request_collaboration(problem_id):
    gate = _require_subscriber("request collaboration")
    if gate:
        return gate

    problem = db.session.get(Problem, problem_id) or abort(404)
    if problem.author_id == current_user.id:
        flash("You can't collaborate on your own problem.", "error")
        return redirect(url_for("problems.detail", problem_id=problem_id))

    existing = Collaboration.query.filter_by(
        problem_id=problem.id, user_id=current_user.id
    ).first()
    if existing:
        flash("You already sent a collaboration request.", "info")
        return redirect(url_for("problems.detail", problem_id=problem_id))

    form = CollaborateForm()
    if not form.validate_on_submit():
        flash("Please fix the collaboration form.", "error")
        return redirect(url_for("problems.detail", problem_id=problem_id))

    collab = Collaboration(
        problem=problem,
        user=current_user,
        message=form.message.data.strip(),
    )
    db.session.add(collab)
    db.session.commit()
    flash("Collaboration request sent to the author.", "success")
    return redirect(url_for("problems.detail", problem_id=problem_id))


@problems_bp.route(
    "/<int:problem_id>/collaborations/<int:collab_id>/<action>", methods=["POST"]
)
@login_required
def manage_collaboration(problem_id, collab_id, action):
    problem = db.session.get(Problem, problem_id) or abort(404)
    if problem.author_id != current_user.id:
        abort(403)

    collab = db.session.get(Collaboration, collab_id)
    if not collab or collab.problem_id != problem.id:
        abort(404)

    if action not in ("accept", "decline"):
        abort(400)

    collab.status = "accepted" if action == "accept" else "declined"
    if action == "accept" and problem.status == "open":
        problem.status = "collaborating"
    db.session.commit()
    flash(f"Request {collab.status}.", "success")
    return redirect(url_for("problems.detail", problem_id=problem_id))


@problems_bp.route("/<int:problem_id>/status", methods=["POST"])
@login_required
def update_status(problem_id):
    problem = db.session.get(Problem, problem_id) or abort(404)
    if problem.author_id != current_user.id:
        abort(403)

    new_status = request.form.get("status")
    if new_status not in ("open", "exploring", "collaborating", "closed"):
        flash("Invalid status.", "error")
        return redirect(url_for("problems.detail", problem_id=problem_id))

    problem.status = new_status
    db.session.commit()
    flash("Status updated.", "success")
    return redirect(url_for("problems.detail", problem_id=problem_id))


@problems_bp.route("/mine")
@login_required
def my_problems():
    posted = current_user.problems.order_by(Problem.created_at.desc()).all()
    collaborating = (
        Collaboration.query.filter_by(user_id=current_user.id, status="accepted")
        .order_by(Collaboration.created_at.desc())
        .all()
    )
    pending = (
        Collaboration.query.filter_by(user_id=current_user.id, status="pending")
        .order_by(Collaboration.created_at.desc())
        .all()
    )
    return render_template(
        "problems/mine.html",
        posted=posted,
        collaborating=collaborating,
        pending=pending,
    )
