from flask import Blueprint, flash, redirect, render_template, url_for
from flask_login import current_user, login_required
from sqlalchemy import and_, or_

from app.extensions import db
from app.forms import MessageForm
from app.models import Connection, Message, User

inbox_bp = Blueprint("inbox", __name__, url_prefix="/inbox")


def _can_message(user_id):
    if user_id == current_user.id:
        return False
    return (
        Connection.query.filter(
            Connection.status == "accepted",
            or_(
                and_(
                    Connection.requester_id == current_user.id,
                    Connection.recipient_id == user_id,
                ),
                and_(
                    Connection.requester_id == user_id,
                    Connection.recipient_id == current_user.id,
                ),
            ),
        ).first()
        is not None
    )


@inbox_bp.route("/", strict_slashes=False)
@login_required
def index():
    sent_ids = {
        r[0]
        for r in db.session.query(Message.recipient_id)
        .filter(Message.sender_id == current_user.id)
        .distinct()
    }
    received_ids = {
        r[0]
        for r in db.session.query(Message.sender_id)
        .filter(Message.recipient_id == current_user.id)
        .distinct()
    }
    partner_ids = sent_ids | received_ids
    partners = (
        User.query.filter(User.id.in_(partner_ids)).all() if partner_ids else []
    )
    unread_count = Message.query.filter_by(
        recipient_id=current_user.id, is_read=False
    ).count()

    return render_template(
        "inbox/index.html",
        partners=partners,
        unread_count=unread_count,
    )


@inbox_bp.route("/<username>", methods=["GET", "POST"])
@login_required
def thread(username):
    other = User.query.filter_by(username=username).first_or_404()
    if not _can_message(other.id):
        flash("You can only message accepted connections.", "warning")
        return redirect(url_for("inbox.index"))

    form = MessageForm()
    if form.validate_on_submit():
        db.session.add(
            Message(
                sender=current_user,
                recipient=other,
                body=form.body.data.strip(),
            )
        )
        db.session.commit()
        flash("Message sent.", "success")
        return redirect(url_for("inbox.thread", username=username))

    messages = (
        Message.query.filter(
            or_(
                and_(
                    Message.sender_id == current_user.id,
                    Message.recipient_id == other.id,
                ),
                and_(
                    Message.sender_id == other.id,
                    Message.recipient_id == current_user.id,
                ),
            )
        )
        .order_by(Message.created_at.asc())
        .all()
    )

    Message.query.filter_by(
        sender_id=other.id, recipient_id=current_user.id, is_read=False
    ).update({"is_read": True})
    db.session.commit()

    return render_template(
        "inbox/thread.html",
        other=other,
        messages=messages,
        form=form,
    )
