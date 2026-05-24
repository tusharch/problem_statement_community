from datetime import timezone

from sqlalchemy import and_, or_
from sqlalchemy.orm import Session, joinedload

from app.config import settings
from app.models import Comment, Connection, Message, Problem, ProblemReaction, User
from app.schemas import ProblemOut, UserPublic


def photo_url(filename: str | None) -> str | None:
    if not filename:
        return None
    return f"/uploads/photos/{filename}"


def user_public(user: User) -> UserPublic:
    return UserPublic(
        id=user.id,
        username=user.username,
        first_name=user.first_name,
        last_name=user.last_name,
        full_name=user.full_name,
        linkedin_url=user.linkedin_url,
        location=user.location,
        industry=user.industry,
        is_technical=user.is_technical,
        technical_label="Technical" if user.is_technical else "Non-technical",
        bio=user.bio or "",
        photo_url=photo_url(user.photo_filename),
    )


def problem_counts(db: Session, problem: Problem) -> tuple[int, int, int]:
    likes = db.query(ProblemReaction).filter_by(problem_id=problem.id, value=1).count()
    dislikes = db.query(ProblemReaction).filter_by(problem_id=problem.id, value=-1).count()
    comments = db.query(Comment).filter_by(problem_id=problem.id).count()
    return likes, dislikes, comments


def problem_out(db: Session, problem: Problem, current_user: User | None = None) -> ProblemOut:
    likes, dislikes, comments = problem_counts(db, problem)
    user_reaction = None
    if current_user:
        r = (
            db.query(ProblemReaction)
            .filter_by(problem_id=problem.id, user_id=current_user.id)
            .first()
        )
        user_reaction = r.value if r else None

    tags = [t.strip() for t in (problem.tags or "").split(",") if t.strip()]
    body = problem.body
    summary = (body[:200] + "…") if len(body) > 200 else body
    attachments = [
        {
            "url": f"/uploads/problems/{problem.id}/{a.filename}",
            "name": a.original_name,
        }
        for a in problem.attachments
    ]

    return ProblemOut(
        id=problem.id,
        title=problem.title,
        industry=problem.industry,
        body=problem.body,
        pain_level=problem.pain_level,
        tags=problem.tags or "",
        tag_list=tags,
        summary=summary,
        author=user_public(problem.author),
        like_count=likes,
        dislike_count=dislikes,
        comment_count=comments,
        user_reaction=user_reaction,
        created_at=problem.created_at,
        attachments=attachments,
    )


def hot_score(problem: Problem, likes: int, comments: int) -> float:
    created = problem.created_at
    if created.tzinfo is None:
        created = created.replace(tzinfo=timezone.utc)
    from datetime import datetime, timezone as tz

    hours = max((datetime.now(tz.utc) - created).total_seconds() / 3600, 1)
    return (likes + comments * 2) / (hours**1.5)


def get_connection(db: Session, a_id: int, b_id: int) -> Connection | None:
    return (
        db.query(Connection)
        .filter(
            or_(
                and_(Connection.requester_id == a_id, Connection.recipient_id == b_id),
                and_(Connection.requester_id == b_id, Connection.recipient_id == a_id),
            )
        )
        .first()
    )


def can_message(db: Session, user_id: int, other_id: int) -> bool:
    conn = get_connection(db, user_id, other_id)
    return conn is not None and conn.status == "accepted"
