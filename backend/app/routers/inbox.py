from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy import and_, or_
from sqlalchemy.orm import Session

from app.database import get_db
from app.deps import get_current_user
from app.models import Connection, Message, User
from app.schemas import MessageIn, MessageOut, UserPublic
from app.services import can_message, user_public

router = APIRouter(prefix="/api/inbox", tags=["inbox"])


@router.get("/partners", response_model=list[UserPublic])
def partners(db: Session = Depends(get_db), user: User = Depends(get_current_user)):
    conns = (
        db.query(Connection)
        .filter(
            Connection.status == "accepted",
            or_(
                Connection.requester_id == user.id,
                Connection.recipient_id == user.id,
            ),
        )
        .all()
    )
    ids = set()
    result = []
    for c in conns:
        other_id = c.recipient_id if c.requester_id == user.id else c.requester_id
        if other_id not in ids:
            ids.add(other_id)
            other = db.get(User, other_id)
            if other:
                result.append(user_public(other))
    return result


@router.get("/{username}", response_model=list[MessageOut])
def thread(
    username: str,
    db: Session = Depends(get_db),
    user: User = Depends(get_current_user),
):
    other = db.query(User).filter_by(username=username).first()
    if not other:
        raise HTTPException(404)
    if not can_message(db, user.id, other.id):
        raise HTTPException(403, "Accepted connection required")

    messages = (
        db.query(Message)
        .filter(
            or_(
                and_(Message.sender_id == user.id, Message.recipient_id == other.id),
                and_(Message.sender_id == other.id, Message.recipient_id == user.id),
            )
        )
        .order_by(Message.created_at.asc())
        .all()
    )
    db.query(Message).filter_by(
        sender_id=other.id, recipient_id=user.id, is_read=False
    ).update({"is_read": True})
    db.commit()
    return [
        MessageOut(
            id=m.id,
            body=m.body,
            sender_id=m.sender_id,
            recipient_id=m.recipient_id,
            is_read=m.is_read,
            created_at=m.created_at,
        )
        for m in messages
    ]


@router.post("/{username}", response_model=MessageOut)
def send(
    username: str,
    data: MessageIn,
    db: Session = Depends(get_db),
    user: User = Depends(get_current_user),
):
    other = db.query(User).filter_by(username=username).first()
    if not other:
        raise HTTPException(404)
    if not can_message(db, user.id, other.id):
        raise HTTPException(403)
    m = Message(sender_id=user.id, recipient_id=other.id, body=data.body.strip())
    db.add(m)
    db.commit()
    db.refresh(m)
    return MessageOut(
        id=m.id,
        body=m.body,
        sender_id=m.sender_id,
        recipient_id=m.recipient_id,
        is_read=m.is_read,
        created_at=m.created_at,
    )
