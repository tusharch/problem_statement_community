import os
from datetime import timedelta

from dotenv import load_dotenv

load_dotenv()

BASE_DIR = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))


class Config:
    SECRET_KEY = os.environ.get("SECRET_KEY", "dev-only-change-in-production")
    SQLALCHEMY_DATABASE_URI = os.environ.get(
        "DATABASE_URL", "sqlite:///problemforge.db"
    )
    SQLALCHEMY_TRACK_MODIFICATIONS = False
    REMEMBER_COOKIE_DURATION = timedelta(days=14)
    MAX_CONTENT_LENGTH = 16 * 1024 * 1024  # 16 MB
    UPLOAD_FOLDER = os.path.join(BASE_DIR, "uploads")

    SUBSCRIPTION_PRICE_MONTHLY = 10
    FREE_COMMENT_LIMIT = 5

    # Paddle (https://www.paddle.com)
    PADDLE_ENVIRONMENT = os.environ.get("PADDLE_ENVIRONMENT", "sandbox")
    PADDLE_API_KEY = os.environ.get("PADDLE_API_KEY", "")
    PADDLE_PRICE_ID = os.environ.get("PADDLE_PRICE_ID", "")
    PADDLE_WEBHOOK_SECRET = os.environ.get("PADDLE_WEBHOOK_SECRET", "")
    PADDLE_CHECKOUT_URL = os.environ.get("PADDLE_CHECKOUT_URL", "")
