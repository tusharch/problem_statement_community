from datetime import datetime

from pydantic import BaseModel, EmailStr, Field, HttpUrl


class TokenOut(BaseModel):
    access_token: str
    token_type: str = "bearer"


class UserOut(BaseModel):
    id: int
    username: str
    email: str
    first_name: str
    last_name: str
    full_name: str
    linkedin_url: str = ""
    location: str
    industry: str
    is_technical: bool
    technical_label: str
    bio: str
    photo_url: str | None = None
    created_at: datetime

    class Config:
        from_attributes = True


class UserPublic(BaseModel):
    id: int
    username: str
    first_name: str
    last_name: str
    full_name: str
    linkedin_url: str = ""
    location: str
    industry: str
    is_technical: bool
    technical_label: str
    bio: str
    photo_url: str | None = None


class LoginIn(BaseModel):
    login: str
    password: str


class ProblemOut(BaseModel):
    id: int
    title: str
    industry: str
    body: str
    pain_level: int
    tags: str
    tag_list: list[str]
    summary: str
    author: UserPublic
    like_count: int
    dislike_count: int
    comment_count: int
    user_reaction: int | None = None
    created_at: datetime
    attachments: list[dict] = []


class CommentOut(BaseModel):
    id: int
    body: str
    author: UserPublic
    created_at: datetime


class CommentIn(BaseModel):
    body: str = Field(min_length=5, max_length=3000)


class ConnectionOut(BaseModel):
    id: int
    status: str
    message: str
    requester: UserPublic
    recipient: UserPublic
    created_at: datetime


class MessageOut(BaseModel):
    id: int
    body: str
    sender_id: int
    recipient_id: int
    is_read: bool
    created_at: datetime


class MessageIn(BaseModel):
    body: str = Field(min_length=1, max_length=5000)


class HomeOut(BaseModel):
    recent: list[ProblemOut]
    top_liked: list[ProblemOut]
