from datetime import datetime, timezone

from flask_login import UserMixin
from sqlalchemy import UniqueConstraint, and_, or_
from werkzeug.security import check_password_hash, generate_password_hash

from app.extensions import db, login_manager


def utcnow():
    return datetime.now(timezone.utc)


class User(UserMixin, db.Model):
    __tablename__ = "users"

    id = db.Column(db.Integer, primary_key=True)
    username = db.Column(db.String(64), unique=True, nullable=False, index=True)
    email = db.Column(db.String(120), unique=True, nullable=False, index=True)
    password_hash = db.Column(db.String(256), nullable=False)
    first_name = db.Column(db.String(64), nullable=False, default="")
    last_name = db.Column(db.String(64), nullable=False, default="")
    linkedin_url = db.Column(db.String(255), nullable=True)
    location = db.Column(db.String(120), nullable=True)
    resume_filename = db.Column(db.String(255), nullable=True)
    experience = db.Column(db.Text, nullable=True)
    education = db.Column(db.Text, nullable=True)
    photo_filename = db.Column(db.String(255), nullable=True)
    is_technical = db.Column(db.Boolean, nullable=False, default=True)
    domain = db.Column(db.String(120), nullable=True, index=True)
    bio = db.Column(db.String(500), default="")
    is_subscriber = db.Column(db.Boolean, default=False, nullable=False)
    subscription_started_at = db.Column(db.DateTime, nullable=True)
    paddle_customer_id = db.Column(db.String(64), nullable=True)
    created_at = db.Column(db.DateTime, default=utcnow, nullable=False)

    problems = db.relationship(
        "Problem", back_populates="author", lazy="dynamic", cascade="all, delete-orphan"
    )
    comments = db.relationship(
        "Comment", back_populates="author", lazy="dynamic", cascade="all, delete-orphan"
    )
    reactions = db.relationship(
        "ProblemReaction",
        back_populates="user",
        lazy="dynamic",
        cascade="all, delete-orphan",
    )
    sent_messages = db.relationship(
        "Message",
        foreign_keys="Message.sender_id",
        back_populates="sender",
        lazy="dynamic",
        cascade="all, delete-orphan",
    )
    received_messages = db.relationship(
        "Message",
        foreign_keys="Message.recipient_id",
        back_populates="recipient",
        lazy="dynamic",
        cascade="all, delete-orphan",
    )

    def set_password(self, password):
        self.password_hash = generate_password_hash(password)

    def check_password(self, password):
        return check_password_hash(self.password_hash, password)

    @property
    def full_name(self):
        return f"{self.first_name} {self.last_name}".strip() or self.username

    @property
    def technical_label(self):
        return "Technical" if self.is_technical else "Non-technical"

    def comment_count(self):
        return self.comments.count()

    def connection_count(self):
        return Connection.query.filter(
            Connection.status == "accepted",
            or_(
                Connection.requester_id == self.id,
                Connection.recipient_id == self.id,
            ),
        ).count()


@login_manager.user_loader
def load_user(user_id):
    return db.session.get(User, int(user_id))


class Problem(db.Model):
    __tablename__ = "problems"

    id = db.Column(db.Integer, primary_key=True)
    title = db.Column(db.String(200), nullable=False)
    domain = db.Column(db.String(120), nullable=False, index=True)
    body = db.Column(db.Text, nullable=False)
    pain_level = db.Column(db.Integer, nullable=False)
    tags = db.Column(db.String(300), default="")
    status = db.Column(db.String(20), default="open", nullable=False)
    author_id = db.Column(db.Integer, db.ForeignKey("users.id"), nullable=False)
    created_at = db.Column(db.DateTime, default=utcnow, nullable=False)
    updated_at = db.Column(
        db.DateTime, default=utcnow, onupdate=utcnow, nullable=False
    )

    author = db.relationship("User", back_populates="problems")
    attachments = db.relationship(
        "ProblemAttachment",
        back_populates="problem",
        lazy="dynamic",
        cascade="all, delete-orphan",
    )
    comments = db.relationship(
        "Comment",
        back_populates="problem",
        lazy="dynamic",
        cascade="all, delete-orphan",
        order_by="Comment.created_at.desc()",
    )
    reactions = db.relationship(
        "ProblemReaction",
        back_populates="problem",
        lazy="dynamic",
        cascade="all, delete-orphan",
    )

    @property
    def tag_list(self):
        if not self.tags:
            return []
        return [t.strip() for t in self.tags.split(",") if t.strip()]

    @property
    def summary(self):
        return (self.body[:200] + "…") if len(self.body) > 200 else self.body

    def comment_count(self):
        return self.comments.count()

    def like_count(self):
        return self.reactions.filter_by(value=1).count()

    def dislike_count(self):
        return self.reactions.filter_by(value=-1).count()

    def score(self):
        return self.like_count() - self.dislike_count()

    def hot_score(self):
        created = self.created_at
        if created.tzinfo is None:
            created = created.replace(tzinfo=timezone.utc)
        hours = max((utcnow() - created).total_seconds() / 3600, 1)
        return (self.like_count() + self.comment_count() * 2) / (hours**1.5)

    def user_reaction(self, user):
        if not user or not user.is_authenticated:
            return None
        r = self.reactions.filter_by(user_id=user.id).first()
        return r.value if r else None


class ProblemAttachment(db.Model):
    __tablename__ = "problem_attachments"

    id = db.Column(db.Integer, primary_key=True)
    problem_id = db.Column(db.Integer, db.ForeignKey("problems.id"), nullable=False)
    filename = db.Column(db.String(255), nullable=False)
    original_name = db.Column(db.String(255), nullable=False)
    created_at = db.Column(db.DateTime, default=utcnow, nullable=False)

    problem = db.relationship("Problem", back_populates="attachments")


class ProblemReaction(db.Model):
    __tablename__ = "problem_reactions"

    id = db.Column(db.Integer, primary_key=True)
    problem_id = db.Column(db.Integer, db.ForeignKey("problems.id"), nullable=False)
    user_id = db.Column(db.Integer, db.ForeignKey("users.id"), nullable=False)
    value = db.Column(db.Integer, nullable=False)  # 1 = like, -1 = dislike
    created_at = db.Column(db.DateTime, default=utcnow, nullable=False)

    __table_args__ = (
        UniqueConstraint("problem_id", "user_id", name="uq_problem_user_reaction"),
    )

    problem = db.relationship("Problem", back_populates="reactions")
    user = db.relationship("User", back_populates="reactions")


class Comment(db.Model):
    __tablename__ = "comments"

    id = db.Column(db.Integer, primary_key=True)
    problem_id = db.Column(db.Integer, db.ForeignKey("problems.id"), nullable=False)
    author_id = db.Column(db.Integer, db.ForeignKey("users.id"), nullable=False)
    body = db.Column(db.Text, nullable=False)
    created_at = db.Column(db.DateTime, default=utcnow, nullable=False)

    problem = db.relationship("Problem", back_populates="comments")
    author = db.relationship("User", back_populates="comments")


class Connection(db.Model):
    __tablename__ = "connections"

    id = db.Column(db.Integer, primary_key=True)
    requester_id = db.Column(db.Integer, db.ForeignKey("users.id"), nullable=False)
    recipient_id = db.Column(db.Integer, db.ForeignKey("users.id"), nullable=False)
    problem_id = db.Column(db.Integer, db.ForeignKey("problems.id"), nullable=True)
    message = db.Column(db.Text, default="")
    status = db.Column(db.String(20), default="pending", nullable=False)
    created_at = db.Column(db.DateTime, default=utcnow, nullable=False)

    __table_args__ = (
        UniqueConstraint("requester_id", "recipient_id", name="uq_connection_pair"),
    )

    requester = db.relationship(
        "User", foreign_keys=[requester_id], backref="sent_connections"
    )
    recipient = db.relationship(
        "User", foreign_keys=[recipient_id], backref="received_connections"
    )
    problem = db.relationship("Problem", backref="connection_requests")


class Message(db.Model):
    __tablename__ = "messages"

    id = db.Column(db.Integer, primary_key=True)
    sender_id = db.Column(db.Integer, db.ForeignKey("users.id"), nullable=False)
    recipient_id = db.Column(db.Integer, db.ForeignKey("users.id"), nullable=False)
    body = db.Column(db.Text, nullable=False)
    is_read = db.Column(db.Boolean, default=False, nullable=False)
    created_at = db.Column(db.DateTime, default=utcnow, nullable=False)

    sender = db.relationship(
        "User", foreign_keys=[sender_id], back_populates="sent_messages"
    )
    recipient = db.relationship(
        "User", foreign_keys=[recipient_id], back_populates="received_messages"
    )


def get_connection(user_a_id, user_b_id):
    return Connection.query.filter(
        or_(
            and_(
                Connection.requester_id == user_a_id,
                Connection.recipient_id == user_b_id,
            ),
            and_(
                Connection.requester_id == user_b_id,
                Connection.recipient_id == user_a_id,
            ),
        )
    ).first()
