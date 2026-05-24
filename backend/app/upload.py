import uuid
from pathlib import Path

from fastapi import UploadFile

from app.config import settings

ALLOWED_PHOTO = {"jpg", "jpeg", "png", "gif", "webp"}
ALLOWED_RESUME = {"pdf", "doc", "docx"}
ALLOWED_ATTACH = ALLOWED_PHOTO | {"pdf"}


def _ext(name: str) -> str:
    return name.rsplit(".", 1)[-1].lower() if "." in name else ""


async def save_file(file: UploadFile | None, subdir: str, allowed: set[str]) -> str | None:
    if not file or not file.filename:
        return None
    ext = _ext(file.filename)
    if ext not in allowed:
        return None
    folder = settings.upload_dir / subdir
    folder.mkdir(parents=True, exist_ok=True)
    stored = f"{uuid.uuid4().hex}.{ext}"
    content = await file.read()
    (folder / stored).write_bytes(content)
    return stored
