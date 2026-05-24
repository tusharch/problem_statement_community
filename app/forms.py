from flask_wtf import FlaskForm
from wtforms import (
    IntegerField,
    PasswordField,
    SelectField,
    StringField,
    SubmitField,
    TextAreaField,
)
from wtforms.validators import (
    DataRequired,
    Email,
    EqualTo,
    Length,
    NumberRange,
    Optional,
    ValidationError,
)

from app.models import User


class RegisterForm(FlaskForm):
    username = StringField(
        "Username",
        validators=[DataRequired(), Length(min=3, max=64)],
    )
    email = StringField("Email", validators=[DataRequired(), Email(), Length(max=120)])
    password = PasswordField(
        "Password", validators=[DataRequired(), Length(min=8, max=128)]
    )
    password2 = PasswordField(
        "Confirm password",
        validators=[DataRequired(), EqualTo("password", message="Passwords must match.")],
    )
    submit = SubmitField("Create account")

    def validate_username(self, username):
        if User.query.filter_by(username=username.data).first():
            raise ValidationError("That username is already taken.")

    def validate_email(self, email):
        if User.query.filter_by(email=email.data).first():
            raise ValidationError("That email is already registered.")


class LoginForm(FlaskForm):
    login = StringField("Username or email", validators=[DataRequired()])
    password = PasswordField("Password", validators=[DataRequired()])
    submit = SubmitField("Sign in")


class ProblemForm(FlaskForm):
    title = StringField(
        "Problem title",
        validators=[DataRequired(), Length(min=10, max=140)],
        description="A clear, specific problem — not a product pitch.",
    )
    summary = TextAreaField(
        "One-line summary",
        validators=[DataRequired(), Length(min=20, max=300)],
        render_kw={"rows": 2},
    )
    body = TextAreaField(
        "Full problem statement",
        validators=[DataRequired(), Length(min=80, max=8000)],
        render_kw={"rows": 10},
        description="Who feels this pain, when, how often, and what they've tried.",
    )
    who_has_it = StringField(
        "Who has this problem?",
        validators=[DataRequired(), Length(min=5, max=200)],
        description="Be specific: role, industry, company size, etc.",
    )
    pain_level = IntegerField(
        "Pain severity (1–10)",
        validators=[DataRequired(), NumberRange(min=1, max=10)],
        default=7,
    )
    tags = StringField(
        "Tags",
        validators=[Optional(), Length(max=200)],
        description="Comma-separated, e.g. b2b, healthcare, logistics",
    )
    submit = SubmitField("Publish problem statement")


class CritiqueForm(FlaskForm):
    strength = TextAreaField(
        "What's strong about this problem?",
        validators=[DataRequired(), Length(min=20, max=2000)],
        render_kw={"rows": 3},
    )
    weakness = TextAreaField(
        "What's weak or unclear?",
        validators=[DataRequired(), Length(min=20, max=2000)],
        render_kw={"rows": 3},
    )
    suggestion = TextAreaField(
        "Suggestions to sharpen it",
        validators=[Optional(), Length(max=2000)],
        render_kw={"rows": 3},
    )
    submit = SubmitField("Post critique")


class CollaborateForm(FlaskForm):
    message = TextAreaField(
        "Why do you want to collaborate?",
        validators=[DataRequired(), Length(min=30, max=1500)],
        render_kw={"rows": 4},
        description="Your background, what you'd bring, and what you're looking for.",
    )
    submit = SubmitField("Request to collaborate")


class ProfileForm(FlaskForm):
    bio = TextAreaField(
        "Bio",
        validators=[Optional(), Length(max=280)],
        render_kw={"rows": 3},
    )
    submit = SubmitField("Save profile")


class ProblemFilterForm(FlaskForm):
    q = StringField("Search", validators=[Optional()])
    tag = StringField("Tag", validators=[Optional()])
    sort = SelectField(
        "Sort by",
        choices=[
            ("newest", "Newest"),
            ("pain", "Highest pain"),
            ("critiques", "Most discussed"),
        ],
        default="newest",
    )
    submit = SubmitField("Filter")
