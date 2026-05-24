from flask import Blueprint, abort, flash, redirect, render_template, request, url_for
from flask_login import current_user, login_required, login_user, logout_user
from sqlalchemy import or_

from app.extensions import db
from app.forms import LoginForm, ProfileForm, RegisterForm
from app.models import Comment, Connection, Problem, User, get_connection
from app.utils import save_upload, upload_url

auth_bp = Blueprint("auth", __name__, url_prefix="/auth")


@auth_bp.route("/register", methods=["GET", "POST"])
def register():
    if current_user.is_authenticated:
        return redirect(url_for("main.index"))

    form = RegisterForm()
    if form.validate_on_submit():
        user = User(
            username=form.username.data.strip(),
            email=form.email.data.lower().strip(),
            first_name=form.first_name.data.strip(),
            last_name=form.last_name.data.strip(),
            linkedin_url=(form.linkedin_url.data or "").strip() or None,
            location=form.location.data.strip(),
            experience=(form.experience.data or "").strip() or None,
            education=(form.education.data or "").strip() or None,
            is_technical=form.is_technical.data == "yes",
            domain=form.domain.data.strip(),
        )
        user.set_password(form.password.data)
        user.resume_filename = save_upload(form.resume.data, "resumes", {"pdf", "doc", "docx"})
        user.photo_filename = save_upload(
            form.photo.data, "photos", {"jpg", "jpeg", "png", "gif", "webp"}
        )
        db.session.add(user)
        db.session.commit()
        flash("Welcome! Join the community to post and connect.", "success")
        login_user(user)
        return redirect(url_for("main.join"))

    return render_template("auth/register.html", form=form)


@auth_bp.route("/login", methods=["GET", "POST"])
def login():
    if current_user.is_authenticated:
        return redirect(url_for("main.index"))

    form = LoginForm()
    if form.validate_on_submit():
        login_value = form.login.data.strip()
        user = User.query.filter(
            (User.username == login_value) | (User.email == login_value.lower())
        ).first()
        if user is None or not user.check_password(form.password.data):
            flash("Invalid username/email or password.", "error")
            return render_template("auth/login.html", form=form)
        login_user(user)
        return redirect(request.args.get("next") or url_for("main.index"))

    return render_template("auth/login.html", form=form)


@auth_bp.route("/logout")
@login_required
def logout():
    logout_user()
    flash("Signed out.", "info")
    return redirect(url_for("main.index"))


@auth_bp.route("/profile", methods=["GET", "POST"])
@login_required
def profile():
    form = ProfileForm(obj=current_user)
    form.is_technical.data = "yes" if current_user.is_technical else "no"

    if form.validate_on_submit():
        current_user.first_name = form.first_name.data.strip()
        current_user.last_name = form.last_name.data.strip()
        current_user.bio = (form.bio.data or "").strip()
        current_user.linkedin_url = (form.linkedin_url.data or "").strip() or None
        current_user.location = (form.location.data or "").strip()
        current_user.domain = (form.domain.data or "").strip()
        current_user.is_technical = form.is_technical.data == "yes"
        current_user.experience = (form.experience.data or "").strip() or None
        current_user.education = (form.education.data or "").strip() or None
        photo = save_upload(
            form.photo.data, "photos", {"jpg", "jpeg", "png", "gif", "webp"}
        )
        if photo:
            current_user.photo_filename = photo
        db.session.commit()
        flash("Profile updated.", "success")
        return redirect(url_for("auth.profile"))

    return render_template(
        "auth/profile.html",
        form=form,
        photo_url=upload_url("photos", current_user.photo_filename),
        my_posts=current_user.problems.order_by(Problem.created_at.desc()).all(),
        my_comments=current_user.comments.order_by(Comment.created_at.desc()).all(),
        my_connections=_accepted_connections(current_user),
        pending_connections=_pending_connections(current_user),
    )


@auth_bp.route("/users/<username>")
def user_profile(username):
    user = User.query.filter_by(username=username).first_or_404()
    conn = None
    if current_user.is_authenticated and current_user.id != user.id:
        conn = get_connection(current_user.id, user.id)

    return render_template(
        "auth/user_profile.html",
        profile_user=user,
        photo_url=upload_url("photos", user.photo_filename),
        problems=user.problems.order_by(Problem.created_at.desc()).limit(20).all(),
        connection=conn,
    )


@auth_bp.route("/users/<username>/connect", methods=["POST"])
@login_required
def connect_user(username):
    recipient = User.query.filter_by(username=username).first_or_404()
    if recipient.id == current_user.id:
        flash("You cannot connect with yourself.", "error")
        return redirect(url_for("auth.user_profile", username=username))

    existing = get_connection(current_user.id, recipient.id)
    if existing:
        flash("Connection request already exists.", "info")
        return redirect(url_for("auth.user_profile", username=username))

    from app.forms import ConnectionRequestForm

    form = ConnectionRequestForm()
    msg = ""
    if form.validate_on_submit():
        msg = (form.message.data or "").strip()

    conn = Connection(
        requester=current_user,
        recipient=recipient,
        message=msg,
    )
    db.session.add(conn)
    db.session.commit()
    flash("Connection request sent.", "success")
    return redirect(url_for("auth.user_profile", username=username))


@auth_bp.route("/connections/<int:conn_id>/<action>", methods=["POST"])
@login_required
def manage_connection(conn_id, action):
    conn = db.session.get(Connection, conn_id)
    if not conn or conn.recipient_id != current_user.id:
        abort(403)
    if action not in ("accept", "decline"):
        abort(400)
    conn.status = "accepted" if action == "accept" else "declined"
    db.session.commit()
    flash(f"Connection {conn.status}.", "success")
    return redirect(url_for("auth.profile"))


def _accepted_connections(user):
    conns = Connection.query.filter(
        Connection.status == "accepted",
        or_(
            Connection.requester_id == user.id,
            Connection.recipient_id == user.id,
        ),
    ).all()
    return [
        (c, c.recipient if c.requester_id == user.id else c.requester)
        for c in conns
    ]


def _pending_connections(user):
    return Connection.query.filter_by(
        recipient_id=user.id, status="pending"
    ).all()
