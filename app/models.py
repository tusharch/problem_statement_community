from datetime import datetime, timezone

from flask_login import UserMixin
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
    bio = db.Column(db.String(280), default="")
    is_subscriber = db.Column(db.Boolean, default=False, nullable=False)
    subscription_started_at = db.Column(db.DateTime, nullable=True)
    created_at = db.Column(db.DateTime, default=utcnow, nullable=False)

    problems = db.relationship(
        "Problem", back_populates="author", lazy="dynamic", cascade="all, delete-orphan"
    )
    critiques = db.relationship(
        "Critique", back_populates="author", lazy="dynamic", cascade="all, delete-orphan"
    )
    collaborations = db.relationship(
        "Collaboration",
        back_populates="user",
        lazy="dynamic",
        cascade="all, delete-orphan",
    )

    def set_password(self, password):
        self.password_hash = generate_password_hash(password)

    def check_password(self, password):
        return check_password_hash(self.password_hash, password)

    @property
    def can_post(self):
        return self.is_subscriber

    @property
    def can_critique_unlimited(self):
        return self.is_subscriber

    def critique_count(self):
        return self.critiques.count()


@login_manager.user_loader
def load_user(user_id):
    return db.session.get(User, int(user_id))


class Problem(db.Model):
    __tablename__ = "problems"

    id = db.Column(db.Integer, primary_key=True)
    title = db.Column(db.String(140), nullable=False)
    summary = db.Column(db.String(300), nullable=False)
    body = db.Column(db.Text, nullable=False)
    who_has_it = db.Column(db.String(200), nullable=False)
    pain_level = db.Column(db.Integer, nullable=False)  # 1–10
    tags = db.Column(db.String(200), default="")
    status = db.Column(
        db.String(20), default="open", nullable=False
    )  # open, exploring, collaborating, closed
    author_id = db.Column(db.Integer, db.ForeignKey("users.id"), nullable=False)
    created_at = db.Column(db.DateTime, default=utcnow, nullable=False)
    updated_at = db.Column(
        db.DateTime, default=utcnow, onupdate=utcnow, nullable=False
    )

    author = db.relationship("User", back_populates="problems")
    critiques = db.relationship(
        "Critique",
        back_populates="problem",
        lazy="dynamic",
        cascade="all, delete-orphan",
        order_by="Critique.created_at.desc()",
    )
    collaborations = db.relationship(
        "Collaboration",
        back_populates="problem",
        lazy="dynamic",
        cascade="all, delete-orphan",
    )

    @property
    def tag_list(self):
        if not self.tags:
            return []
        return [t.strip() for t in self.tags.split(",") if t.strip()]

    def critique_count(self):
        return self.critiques.count()

    def collaborator_count(self):
        return self.collaborations.filter_by(status="accepted").count()

    def pending_collab_count(self):
        return self.collaborations.filter_by(status="pending").count()


class Critique(db.Model):
    __tablename__ = "critiques"

    id = db.Column(db.Integer, primary_key=True)
    problem_id = db.Column(db.Integer, db.ForeignKey("problems.id"), nullable=False)
    author_id = db.Column(db.Integer, db.ForeignKey("users.id"), nullable=False)
    strength = db.Column(db.Text, nullable=False)
    weakness = db.Column(db.Text, nullable=False)
    suggestion = db.Column(db.Text, default="")
    created_at = db.Column(db.DateTime, default=utcnow, nullable=False)

    problem = db.relationship("Problem", back_populates="critiques")
    author = db.relationship("User", back_populates="critiques")


class Collaboration(db.Model):
    __tablename__ = "collaborations"

    id = db.Column(db.Integer, primary_key=True)
    problem_id = db.Column(db.Integer, db.ForeignKey("problems.id"), nullable=False)
    user_id = db.Column(db.Integer, db.ForeignKey("users.id"), nullable=False)
    message = db.Column(db.Text, nullable=False)
    status = db.Column(
        db.String(20), default="pending", nullable=False
    )  # pending, accepted, declined
    created_at = db.Column(db.DateTime, default=utcnow, nullable=False)

    __table_args__ = (
        db.UniqueConstraint("problem_id", "user_id", name="uq_problem_collaborator"),
    )

    problem = db.relationship("Problem", back_populates="collaborations")
    user = db.relationship("User", back_populates="collaborations")
