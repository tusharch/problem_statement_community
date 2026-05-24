from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session, joinedload

from app.database import get_db
from app.deps import get_current_user
from app.models import Problem, User
from app.schemas import ProblemOut, UserPublic
from app.services import problem_out, user_public

router = APIRouter(prefix="/api/search", tags=["search"])


@router.get("/people", response_model=list[UserPublic])
def search_people(
    q: str | None = None,
    industry: str | None = None,
    technical: str | None = None,
    db: Session = Depends(get_db),
    _: User = Depends(get_current_user),
):
    query = db.query(User)
    if q:
        term = f"%{q.strip()}%"
        query = query.filter(
            (User.first_name.ilike(term))
            | (User.last_name.ilike(term))
            | (User.username.ilike(term))
        )
    if industry:
        query = query.filter(User.industry.ilike(f"%{industry.strip()}%"))
    if technical == "yes":
        query = query.filter(User.is_technical.is_(True))
    elif technical == "no":
        query = query.filter(User.is_technical.is_(False))
    users = query.order_by(User.created_at.desc()).limit(50).all()
    return [user_public(u) for u in users]
