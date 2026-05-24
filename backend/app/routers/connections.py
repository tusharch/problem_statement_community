from fastapi import APIRouter, Depends, Form, HTTPException
from sqlalchemy import or_
from sqlalchemy.orm import Session, joinedload

from app.database import get_db
from app.deps import get_current_user
from app.models import Comment, Connection, Problem, User
from app.schemas import ConnectionOut, ProblemOut
from app.services import get_connection, problem_out, user_public

router = APIRouter(prefix="/api/connections", tags=["connections"])


@router.get("", response_model=list[ConnectionOut])
def my_connections(db: Session = Depends(get_db), user: User = Depends(get_current_user)):
    conns = (
        db.query(Connection)
        .options(
            joinedload(Connection.requester),
            joinedload(Connection.recipient),
        )
        .filter(
            or_(Connection.requester_id == user.id, Connection.recipient_id == user.id)
        )
        .order_by(Connection.created_at.desc())
        .all()
    )
    return [
        ConnectionOut(
            id=c.id,
            status=c.status,
            message=c.message or "",
            requester=user_public(c.requester),
            recipient=user_public(c.recipient),
            created_at=c.created_at,
        )
        for c in conns
    ]


@router.post("/users/{username}")
def request_connection(
    username: str,
    message: str = Form(""),
    db: Session = Depends(get_db),
    user: User = Depends(get_current_user),
):
    recipient = db.query(User).filter_by(username=username).first()
    if not recipient:
        raise HTTPException(404)
    if recipient.id == user.id:
        raise HTTPException(400)
    if get_connection(db, user.id, recipient.id):
        raise HTTPException(400, "Already exists")
    db.add(
        Connection(
            requester_id=user.id,
            recipient_id=recipient.id,
            message=message.strip(),
        )
    )
    db.commit()
    return {"ok": True}


@router.post("/{conn_id}/{action}")
def manage(
    conn_id: int,
    action: str,
    db: Session = Depends(get_db),
    user: User = Depends(get_current_user),
):
    conn = db.get(Connection, conn_id)
    if not conn or conn.recipient_id != user.id:
        raise HTTPException(403)
    if action not in ("accept", "decline"):
        raise HTTPException(400)
    conn.status = "accepted" if action == "accept" else "declined"
    db.commit()
    return {"ok": True}


@router.get("/profile/posts", response_model=list[ProblemOut])
def my_posts(db: Session = Depends(get_db), user: User = Depends(get_current_user)):
    problems = (
        db.query(Problem)
        .options(joinedload(Problem.author), joinedload(Problem.attachments))
        .filter_by(author_id=user.id)
        .order_by(Problem.created_at.desc())
        .all()
    )
    return [problem_out(db, p, user) for p in problems]


@router.get("/profile/comments")
def my_comments(db: Session = Depends(get_db), user: User = Depends(get_current_user)):
    comments = (
        db.query(Comment)
        .options(joinedload(Comment.author), joinedload(Comment.problem))
        .filter_by(author_id=user.id)
        .order_by(Comment.created_at.desc())
        .all()
    )
    return [
        {
            "id": c.id,
            "body": c.body,
            "problem_id": c.problem_id,
            "problem_title": c.problem.title if c.problem else "",
            "created_at": c.created_at,
        }
        for c in comments
    ]
