from fastapi import APIRouter, Depends, File, Form, HTTPException, UploadFile
from sqlalchemy.orm import Session

from app.auth_utils import create_access_token, hash_password, verify_password
from app.database import get_db
from app.deps import get_current_user
from app.models import User
from app.schemas import LoginIn, TokenOut, UserOut
from app.services import photo_url, user_public
from app.upload import save_file

router = APIRouter(prefix="/api/auth", tags=["auth"])


@router.post("/register", response_model=TokenOut)
async def register(
    username: str = Form(...),
    email: str = Form(...),
    password: str = Form(...),
    first_name: str = Form(...),
    last_name: str = Form(...),
    linkedin_url: str = Form(...),
    location: str = Form(...),
    industry: str = Form(...),
    is_technical: str = Form(...),
    experience: str = Form(""),
    education: str = Form(""),
    resume: UploadFile | None = File(None),
    photo: UploadFile | None = File(None),
    db: Session = Depends(get_db),
):
    if is_technical not in ("yes", "no"):
        raise HTTPException(400, "Select technical or non-technical")
    if not linkedin_url.strip():
        raise HTTPException(400, "LinkedIn URL is required")
    if not location.strip():
        raise HTTPException(400, "Location is required")
    if not industry.strip():
        raise HTTPException(400, "Industry is required")

    resume_name = await save_file(resume, "resumes", {"pdf", "doc", "docx"})
    has_resume = resume_name is not None
    exp = experience.strip()
    edu = education.strip()
    if not has_resume and (not exp or not edu):
        raise HTTPException(400, "Upload a resume or provide experience and education")

    if db.query(User).filter((User.username == username) | (User.email == email.lower())).first():
        raise HTTPException(400, "Username or email already taken")

    user = User(
        username=username.strip(),
        email=email.lower().strip(),
        password_hash=hash_password(password),
        first_name=first_name.strip(),
        last_name=last_name.strip(),
        linkedin_url=linkedin_url.strip(),
        location=location.strip(),
        industry=industry.strip(),
        is_technical=is_technical == "yes",
        experience=exp or None,
        education=edu or None,
        resume_filename=resume_name,
    )
    photo_name = await save_file(photo, "photos", {"jpg", "jpeg", "png", "gif", "webp"})
    if photo_name:
        user.photo_filename = photo_name

    db.add(user)
    db.commit()
    db.refresh(user)
    token = create_access_token(user.id, user.username)
    return TokenOut(access_token=token)


@router.post("/login", response_model=TokenOut)
def login(data: LoginIn, db: Session = Depends(get_db)):
    login_val = data.login.strip()
    user = (
        db.query(User)
        .filter((User.username == login_val) | (User.email == login_val.lower()))
        .first()
    )
    if not user or not verify_password(data.password, user.password_hash):
        raise HTTPException(401, "Invalid credentials")
    return TokenOut(access_token=create_access_token(user.id, user.username))


@router.get("/me", response_model=UserOut)
def me(user: User = Depends(get_current_user)):
    return UserOut(
        id=user.id,
        username=user.username,
        email=user.email,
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
        created_at=user.created_at,
    )


@router.get("/users/{username}", response_model=UserOut)
def get_user(
    username: str,
    db: Session = Depends(get_db),
    _: User = Depends(get_current_user),
):
    user = db.query(User).filter_by(username=username).first()
    if not user:
        raise HTTPException(404, "User not found")
    return UserOut(
        id=user.id,
        username=user.username,
        email=user.email,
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
        created_at=user.created_at,
    )
