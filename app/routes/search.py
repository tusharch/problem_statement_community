from flask import Blueprint, render_template, request
from sqlalchemy import func

from app.extensions import db
from app.forms import PeopleSearchForm, ProblemSearchForm
from app.models import Comment, Problem, ProblemReaction, User

search_bp = Blueprint("search", __name__, url_prefix="/search")


@search_bp.route("/", strict_slashes=False)
def search():
    tab = request.args.get("tab", "problems")
    problem_form = ProblemSearchForm(request.args, meta={"csrf": False})
    people_form = PeopleSearchForm(request.args, meta={"csrf": False})

    problems = []
    people = []

    if tab == "people":
        people = _search_people(people_form)
    else:
        problems = _search_problems(problem_form)

    return render_template(
        "search/index.html",
        tab=tab,
        problem_form=problem_form,
        people_form=people_form,
        problems=problems,
        people=people,
    )


def _search_problems(form):
    query = Problem.query

    if form.q.data:
        term = f"%{form.q.data.strip()}%"
        query = query.filter(
            (Problem.title.ilike(term))
            | (Problem.body.ilike(term))
            | (Problem.tags.ilike(term))
            | (Problem.domain.ilike(term))
        )
    if form.tag.data:
        query = query.filter(Problem.tags.ilike(f"%{form.tag.data.strip()}%"))
    if form.domain.data:
        query = query.filter(Problem.domain.ilike(f"%{form.domain.data.strip()}%"))

    sort = form.sort.data or "newest"
    if sort == "pain":
        query = query.order_by(Problem.pain_level.desc(), Problem.created_at.desc())
    elif sort == "commented":
        query = (
            query.outerjoin(Comment)
            .group_by(Problem.id)
            .order_by(func.count(Comment.id).desc())
        )
    elif sort == "liked":
        query = (
            query.outerjoin(ProblemReaction)
            .filter((ProblemReaction.value == 1) | (ProblemReaction.id.is_(None)))
            .group_by(Problem.id)
            .order_by(func.coalesce(func.sum(ProblemReaction.value), 0).desc())
        )
    elif sort == "hot":
        problems = query.order_by(Problem.created_at.desc()).limit(100).all()
        return sorted(problems, key=lambda p: p.hot_score(), reverse=True)[:50]
    else:
        query = query.order_by(Problem.created_at.desc())

    return query.limit(50).all()


def _search_people(form):
    query = User.query
    if form.q.data:
        term = f"%{form.q.data.strip()}%"
        query = query.filter(
            (User.first_name.ilike(term))
            | (User.last_name.ilike(term))
            | (User.username.ilike(term))
        )
    if form.domain.data:
        query = query.filter(User.domain.ilike(f"%{form.domain.data.strip()}%"))
    if form.technical.data == "yes":
        query = query.filter_by(is_technical=True)
    elif form.technical.data == "no":
        query = query.filter_by(is_technical=False)

    return query.order_by(User.created_at.desc()).limit(50).all()
