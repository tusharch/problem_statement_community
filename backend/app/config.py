import os
from pathlib import Path

from pydantic_settings import BaseSettings

BASE_DIR = Path(__file__).resolve().parent.parent.parent


class Settings(BaseSettings):
    secret_key: str = "dev-change-me"
    database_url: str = f"sqlite:///{BASE_DIR / 'foundry.db'}"
    upload_dir: Path = BASE_DIR / "uploads"
    access_token_expire_minutes: int = 60 * 24 * 7
    cors_origins: str = "http://localhost:5173,http://127.0.0.1:5173"

    @property
    def cors_origin_list(self) -> list[str]:
        return [o.strip() for o in self.cors_origins.split(",") if o.strip()]

    class Config:
        env_file = BASE_DIR / ".env"


settings = Settings()
settings.upload_dir.mkdir(parents=True, exist_ok=True)
