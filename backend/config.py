"""
VEYRAL Platform — Application Configuration

All settings are loaded from environment variables (or a .env file).
Override any value by setting the corresponding env var before starting the server.
"""

import os
from pathlib import Path
from typing import Optional

from dotenv import load_dotenv
from pydantic_settings import BaseSettings

# Load .env once at module level so all settings pick it up
load_dotenv(dotenv_path=Path(__file__).resolve().parent.parent / ".env", override=True)


class Settings(BaseSettings):
    """Application settings — loaded from environment variables."""

    # ── Application ───────────────────────────────────────────────────────────
    APP_NAME: str = "VEYRAL"
    APP_VERSION: str = "2.0.0"
    DEBUG: bool = False

    # ── API ───────────────────────────────────────────────────────────────────
    API_V1_PREFIX: str = "/api/v1"

    # ── Database ──────────────────────────────────────────────────────────────
    DATABASE_URL: str = "sqlite:///./data/veyral.db"

    # ── JWT Authentication ────────────────────────────────────────────────────
    SECRET_KEY: str = "INSECURE-DEFAULT-CHANGE-ME"   # Override in .env!
    ALGORITHM: str = "HS256"
    ACCESS_TOKEN_EXPIRE_MINUTES: int = 60
    REFRESH_TOKEN_EXPIRE_DAYS: int = 7

    # ── File Upload ───────────────────────────────────────────────────────────
    UPLOAD_DIR: Path = Path("data/uploads")
    MAX_UPLOAD_SIZE: int = 100 * 1024 * 1024        # 100 MB
    ALLOWED_VIDEO_FORMATS: list = [".mp4", ".mov", ".avi", ".mkv", ".webm"]

    # ── CORS ──────────────────────────────────────────────────────────────────
    CORS_ORIGINS: list = [
        "http://localhost:5173",
        "http://127.0.0.1:5173",
        "http://localhost:3000",
        "http://127.0.0.1:3000",
    ]

    # ── Security ──────────────────────────────────────────────────────────────
    ALLOWED_HOSTS: list = ["localhost", "127.0.0.1", "0.0.0.0", "*"]

    # ── AI ────────────────────────────────────────────────────────────────────
    GEMINI_API_KEY: Optional[str] = None
    YOUTUBE_API_KEY: Optional[str] = None
    AI_INSIGHTS_ENABLED: bool = True

    # ── Credits ───────────────────────────────────────────────────────────────
    MONTHLY_FREE_CREDITS: int = 5

    # ── VEYRAL Intelligence ───────────────────────────────────────────────────
    VEYRAL_ENABLED: bool = True
    VEYRAL_VERSION: str = "2.0.0"
    VEYRAL_PREMIUM_CREDIT_COST: int = 1
    VEYRAL_HOOK_CREDIT_COST: int = 1
    VEYRAL_RETENTION_CREDIT_COST: int = 1
    VEYRAL_DNA_CREDIT_COST: int = 1

    # ── Analysis ──────────────────────────────────────────────────────────────
    ANALYSIS_TIMEOUT: int = 300         # seconds
    MAX_VIDEO_DURATION: int = 360       # seconds

    # ── Email (optional — configure for OTP / notifications) ─────────────────
    MAIL_USERNAME: str = "apikey"
    MAIL_PASSWORD: str = "change-me"
    MAIL_FROM: str = "noreply@veyral.app"
    MAIL_PORT: int = 587
    MAIL_SERVER: str = "smtp.sendgrid.net"
    MAIL_STARTTLS: bool = True
    MAIL_SSL_TLS: bool = False
    USE_CREDENTIALS: bool = True
    VALIDATE_CERTS: bool = True

    class Config:
        env_file = ".env"
        env_file_encoding = "utf-8"
        case_sensitive = True
        extra = "ignore"

    def model_post_init(self, __context):
        """Resolve relative paths to absolute paths after init."""
        project_root = Path(__file__).resolve().parent.parent

        # Absolute database path
        if self.DATABASE_URL.startswith("sqlite:///./"):
            db_rel = self.DATABASE_URL.replace("sqlite:///./", "")
            self.DATABASE_URL = f"sqlite:///{project_root / db_rel}"

        # Absolute upload directory
        if not self.UPLOAD_DIR.is_absolute():
            self.UPLOAD_DIR = project_root / self.UPLOAD_DIR

        # Pull keys from env if pydantic-settings missed them
        if not self.GEMINI_API_KEY:
            self.GEMINI_API_KEY = os.getenv("GEMINI_API_KEY")
        if not self.YOUTUBE_API_KEY:
            self.YOUTUBE_API_KEY = os.getenv("YOUTUBE_API_KEY")


# ── Singleton ─────────────────────────────────────────────────────────────────
settings = Settings()

# Ensure upload directory exists
settings.UPLOAD_DIR.mkdir(parents=True, exist_ok=True)
