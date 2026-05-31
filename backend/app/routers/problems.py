from fastapi import APIRouter, Depends, File, Form, HTTPException, UploadFile
from sqlalchemy.orm import Session, joinedload

from app.database import get_db
from app.deps import get_current_user, get_optional_user
from app.models import Comment, Connection, Problem, ProblemAttachment, ProblemReaction, User
from app.schemas import CommentIn, CommentOut, HomeOut, ProblemOut
from app.services import get_connection, problem_out, user_public
from app.upload import save_file

router = APIRouter(prefix="/api/problems", tags=["problems"])


@router.get("/home", response_model=HomeOut)
def home(db: Session = Depends(get_db), user: User | None = Depends(get_optional_user)):
    recent_q = (
        db.query(Problem)
        .options(joinedload(Problem.author), joinedload(Problem.attachments))
        .order_by(Problem.created_at.desc())
        .limit(2)
        .all()
    )
    all_recent = (
        db.query(Problem)
        .options(joinedload(Problem.author), joinedload(Problem.attachments))
        .order_by(Problem.created_at.desc())
        .limit(20)
        .all()
    )
    top = sorted(
        all_recent,
        key=lambda p: problem_out(db, p, user).like_count,
        reverse=True,
    )[:2]
    return HomeOut(
        recent=[problem_out(db, p, user) for p in recent_q],
        top_liked=[problem_out(db, p, user) for p in top],
    )


@router.get("", response_model=list[ProblemOut])
def list_problems(
    q: str | None = None,
    tag: str | None = None,
    industry: str | None = None,
    sort: str = "newest",
    db: Session = Depends(get_db),
    user: User = Depends(get_current_user),
):
    query = db.query(Problem).options(
        joinedload(Problem.author), joinedload(Problem.attachments)
    )
    if q:
        term = f"%{q.strip()}%"
        query = query.filter(
            (Problem.title.ilike(term))
            | (Problem.body.ilike(term))
            | (Problem.tags.ilike(term))
        )
    if tag:
        query = query.filter(Problem.tags.ilike(f"%{tag.strip()}%"))
    if industry:
        query = query.filter(Problem.industry.ilike(f"%{industry.strip()}%"))

    problems = query.order_by(Problem.created_at.desc()).limit(100).all()

    if sort == "pain":
        problems.sort(key=lambda p: (-p.pain_level, p.created_at), reverse=False)
    elif sort == "liked":
        problems.sort(
            key=lambda p: problem_out(db, p, user).like_count, reverse=True
        )
    elif sort == "commented":
        problems.sort(
            key=lambda p: problem_out(db, p, user).comment_count, reverse=True
        )
    elif sort == "hot":
        problems.sort(
            key=lambda p: (
                problem_out(db, p, user).like_count
                + problem_out(db, p, user).comment_count * 2
            ),
            reverse=True,
        )

    return [problem_out(db, p, user) for p in problems[:50]]


@router.post("", response_model=ProblemOut)
async def create_problem(
    title: str = Form(...),
    industry: str = Form(...),
    body: str = Form(...),
    pain_level: int = Form(...),
    tags: str = Form(""),
    attachments: list[UploadFile] = File(default=[]),
    db: Session = Depends(get_db),
    user: User = Depends(get_current_user),
):
    problem = Problem(
        title=title.strip()[:200],
        industry=industry.strip(),
        body=body.strip(),
        pain_level=max(1, min(10, pain_level)),
        tags=tags.strip(),
        author_id=user.id,
    )
    db.add(problem)
    db.flush()
    for f in attachments:
        stored = await save_file(
            f, f"problems/{problem.id}", {"jpg", "jpeg", "png", "gif", "webp", "pdf"}
        )
        if stored and f.filename:
            db.add(
                ProblemAttachment(
                    problem_id=problem.id,
                    filename=stored,
                    original_name=f.filename,
                )
            )
    db.commit()
    db.refresh(problem)
    problem.author = user
    return problem_out(db, problem, user)


@router.get("/{problem_id}", response_model=ProblemOut)
def get_problem(
    problem_id: int,
    db: Session = Depends(get_db),
    user: User = Depends(get_current_user),
):
    problem = (
        db.query(Problem)
        .options(joinedload(Problem.author), joinedload(Problem.attachments))
        .filter_by(id=problem_id)
        .first()
    )
    if not problem:
        raise HTTPException(404)
    return problem_out(db, problem, user)


@router.get("/{problem_id}/comments", response_model=list[CommentOut])
def list_comments(
    problem_id: int,
    db: Session = Depends(get_db),
    user: User = Depends(get_current_user),
):
    comments = (
        db.query(Comment)
        .options(joinedload(Comment.author))
        .filter_by(problem_id=problem_id)
        .order_by(Comment.created_at.desc())
        .all()
    )
    return [
        CommentOut(
            id=c.id,
            body=c.body,
            author=user_public(c.author),
            created_at=c.created_at,
        )
        for c in comments
    ]


@router.post("/{problem_id}/comments", response_model=CommentOut)
def add_comment(
    problem_id: int,
    data: CommentIn,
    db: Session = Depends(get_db),
    user: User = Depends(get_current_user),
):
    if not db.get(Problem, problem_id):
        raise HTTPException(404)
    c = Comment(problem_id=problem_id, author_id=user.id, body=data.body.strip())
    db.add(c)
    db.commit()
    db.refresh(c)
    c.author = user
    return CommentOut(
        id=c.id, body=c.body, author=user_public(user), created_at=c.created_at
    )


@router.post("/{problem_id}/react/{value}")
def react(
    problem_id: int,
    value: int,
    db: Session = Depends(get_db),
    user: User = Depends(get_current_user),
):
    if value not in (1, -1):
        raise HTTPException(400)
    if not db.get(Problem, problem_id):
        raise HTTPException(404)
    existing = (
        db.query(ProblemReaction)
        .filter_by(problem_id=problem_id, user_id=user.id)
        .first()
    )
    if existing:
        if existing.value == value:
            db.delete(existing)
        else:
            existing.value = value
    else:
        db.add(ProblemReaction(problem_id=problem_id, user_id=user.id, value=value))
    db.commit()
    return {"ok": True}


@router.post("/{problem_id}/connect")
def connect_from_problem(
    problem_id: int,
    message: str = Form(""),
    db: Session = Depends(get_db),
    user: User = Depends(get_current_user),
):
    problem = db.get(Problem, problem_id)
    if not problem:
        raise HTTPException(404)
    if problem.author_id == user.id:
        raise HTTPException(400, "Cannot connect with yourself")
    if get_connection(db, user.id, problem.author_id):
        raise HTTPException(400, "Connection already exists")
    db.add(
        Connection(
            requester_id=user.id,
            recipient_id=problem.author_id,
            problem_id=problem_id,
            message=message.strip()
            or f"Interested after reading: {problem.title[:80]}",
        )
    )
    db.commit()
    return {"ok": True}
