import os
import uuid

from flask import current_app
from werkzeug.utils import secure_filename

ALLOWED_IMAGE = frozenset({"png", "jpg", "jpeg", "gif", "webp"})
ALLOWED_RESUME = frozenset({"pdf", "doc", "docx"})
ALLOWED_ATTACHMENT = ALLOWED_IMAGE | frozenset({"pdf"})


def _ext(filename):
    return filename.rsplit(".", 1)[-1].lower() if "." in filename else ""


def allowed_file(filename, allowed):
    return _ext(filename) in allowed


def upload_folder(subfolder):
    base = current_app.config["UPLOAD_FOLDER"]
    path = os.path.join(base, subfolder)
    os.makedirs(path, exist_ok=True)
    return path


def save_upload(file_storage, subfolder, allowed):
    if not file_storage or not file_storage.filename:
        return None
    if not allowed_file(file_storage.filename, allowed):
        return None
    original = secure_filename(file_storage.filename)
    stored = f"{uuid.uuid4().hex}.{_ext(original)}"
    folder = upload_folder(subfolder)
    file_storage.save(os.path.join(folder, stored))
    return stored


def upload_url(subfolder, filename):
    if not filename:
        return None
    return f"/uploads/{subfolder}/{filename}"
