from flask_wtf import FlaskForm
from flask_wtf.file import FileAllowed, FileField, MultipleFileField
from wtforms import (
    BooleanField,
    IntegerField,
    PasswordField,
    RadioField,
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
    URL,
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
        validators=[DataRequired(), EqualTo("password")],
    )
    first_name = StringField("First name", validators=[DataRequired(), Length(max=64)])
    last_name = StringField("Last name", validators=[DataRequired(), Length(max=64)])
    linkedin_url = StringField(
        "LinkedIn URL",
        validators=[Optional(), URL(), Length(max=255)],
    )
    location = StringField("Location", validators=[DataRequired(), Length(max=120)])
    is_technical = RadioField(
        "Background",
        choices=[("yes", "Technical"), ("no", "Non-technical")],
        validators=[DataRequired()],
    )
    domain = StringField(
        "Primary domain / industry",
        validators=[DataRequired(), Length(max=120)],
        description="e.g. Healthcare, Fintech, Logistics",
    )
    resume = FileField(
        "Resume (PDF or Word)",
        validators=[
            Optional(),
            FileAllowed(["pdf", "doc", "docx"], "PDF or Word only."),
        ],
    )
    experience = TextAreaField(
        "Experience",
        validators=[Optional(), Length(max=4000)],
        render_kw={"rows": 4},
        description="Required if you do not upload a resume.",
    )
    education = TextAreaField(
        "Education",
        validators=[Optional(), Length(max=2000)],
        render_kw={"rows": 3},
        description="Required if you do not upload a resume.",
    )
    photo = FileField(
        "Profile photo (optional)",
        validators=[Optional(), FileAllowed(["jpg", "jpeg", "png", "gif", "webp"])],
    )
    submit = SubmitField("Create account")

    def validate_username(self, username):
        if User.query.filter_by(username=username.data).first():
            raise ValidationError("That username is already taken.")

    def validate_email(self, email):
        if User.query.filter_by(email=email.data.lower()).first():
            raise ValidationError("That email is already registered.")

    def validate(self, extra_validators=None):
        if not super().validate(extra_validators):
            return False
        has_resume = self.resume.data and self.resume.data.filename
        has_exp_edu = (
            (self.experience.data or "").strip()
            and (self.education.data or "").strip()
        )
        if not has_resume and not has_exp_edu:
            msg = "Upload a resume, or provide both experience and education."
            self.experience.errors.append(msg)
            self.education.errors.append(msg)
            return False
        return True


class LoginForm(FlaskForm):
    login = StringField("Username or email", validators=[DataRequired()])
    password = PasswordField("Password", validators=[DataRequired()])
    submit = SubmitField("Sign in")


class ProblemForm(FlaskForm):
    title = StringField(
        "Title",
        validators=[DataRequired(), Length(min=10, max=200)],
    )
    domain = StringField(
        "Domain / industry",
        validators=[DataRequired(), Length(max=120)],
    )
    body = TextAreaField(
        "Problem description",
        validators=[DataRequired(), Length(min=80, max=12000)],
        render_kw={"rows": 12},
    )
    pain_level = IntegerField(
        "Pain rating (1–10)",
        validators=[DataRequired(), NumberRange(min=1, max=10)],
        default=7,
    )
    tags = StringField(
        "Tags for search",
        validators=[Optional(), Length(max=300)],
        description="Comma-separated",
    )
    attachments = MultipleFileField(
        "Pictures / attachments (optional)",
        validators=[
            Optional(),
            FileAllowed(["jpg", "jpeg", "png", "gif", "webp", "pdf"]),
        ],
    )
    submit = SubmitField("Publish problem")


class CommentForm(FlaskForm):
    body = TextAreaField(
        "Comment",
        validators=[DataRequired(), Length(min=5, max=3000)],
        render_kw={"rows": 3},
    )
    submit = SubmitField("Post comment")


class ConnectionRequestForm(FlaskForm):
    message = TextAreaField(
        "Message (optional)",
        validators=[Optional(), Length(max=500)],
        render_kw={"rows": 2},
    )
    submit = SubmitField("Send connection request")


class MessageForm(FlaskForm):
    body = TextAreaField(
        "Message",
        validators=[DataRequired(), Length(min=1, max=5000)],
        render_kw={"rows": 4},
    )
    submit = SubmitField("Send")


class ProfileForm(FlaskForm):
    first_name = StringField("First name", validators=[DataRequired(), Length(max=64)])
    last_name = StringField("Last name", validators=[DataRequired(), Length(max=64)])
    bio = TextAreaField("Bio", validators=[Optional(), Length(max=500)], render_kw={"rows": 3})
    linkedin_url = StringField("LinkedIn", validators=[Optional(), URL(), Length(max=255)])
    location = StringField("Location", validators=[Optional(), Length(max=120)])
    domain = StringField("Domain / industry", validators=[Optional(), Length(max=120)])
    is_technical = RadioField(
        "Background",
        choices=[("yes", "Technical"), ("no", "Non-technical")],
    )
    experience = TextAreaField("Experience", validators=[Optional()], render_kw={"rows": 4})
    education = TextAreaField("Education", validators=[Optional()], render_kw={"rows": 3})
    photo = FileField(
        "Update photo",
        validators=[Optional(), FileAllowed(["jpg", "jpeg", "png", "gif", "webp"])],
    )
    submit = SubmitField("Save profile")


class ProblemSearchForm(FlaskForm):
    q = StringField("Keywords", validators=[Optional()])
    tag = StringField("Tag", validators=[Optional()])
    domain = StringField("Domain", validators=[Optional()])
    sort = SelectField(
        "Sort",
        choices=[
            ("newest", "Most recent"),
            ("liked", "Most liked"),
            ("commented", "Most commented"),
            ("hot", "Hot"),
            ("pain", "Highest pain"),
        ],
        default="newest",
    )
    submit = SubmitField("Search")


class PeopleSearchForm(FlaskForm):
    q = StringField("Name", validators=[Optional()])
    domain = StringField("Domain", validators=[Optional()])
    technical = SelectField(
        "Background",
        choices=[
            ("", "Any"),
            ("yes", "Technical"),
            ("no", "Non-technical"),
        ],
        default="",
    )
    submit = SubmitField("Search people")
