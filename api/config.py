"""
FastAPI Application Configuration

Environment-specific settings for the Viral Video Optimizer API.
"""

import os
from pathlib import Path
from typing import Optional
from pydantic_settings import BaseSettings


class Settings(BaseSettings):
    """Application settings loaded from environment variables."""
    
    # Application
    APP_NAME: str = "Viral Video Optimizer API"
    APP_VERSION: str = "2.0.0"
    DEBUG: bool = True
    
    # API
    API_V1_PREFIX: str = "/api/v1"
    
    # Database - Using SQLite for easy setup (no Docker required)
    DATABASE_URL: str = "sqlite:///./data/viral_optimizer_secure.db"
    
    # JWT Authentication
    SECRET_KEY: str = "your-secret-key-change-in-production"  # Change this!
    ALGORITHM: str = "HS256"
    ACCESS_TOKEN_EXPIRE_MINUTES: int = 30
    REFRESH_TOKEN_EXPIRE_DAYS: int = 7
    
    # File Upload
    UPLOAD_DIR: Path = Path("data/uploads")
    MAX_UPLOAD_SIZE: int = 100 * 1024 * 1024  # 100MB
    ALLOWED_VIDEO_FORMATS: list = [".mp4", ".mov", ".avi", ".mkv", ".webm"]
    
    # CORS
    CORS_ORIGINS: list = [
        "http://localhost:5173",
        "http://127.0.0.1:5173",
        "http://localhost:3000",
        "http://127.0.0.1:3000",
    ]
    
    # Background Tasks
    CELERY_BROKER_URL: str = "redis://localhost:6379/0"
    CELERY_RESULT_BACKEND: str = "redis://localhost:6379/0"
    
    # Analysis Settings
    ANALYSIS_TIMEOUT: int = 300  # 5 minutes
    
    # Gemini AI
    GEMINI_API_KEY: Optional[str] = None
    
    # YouTube Data API v3
    YOUTUBE_API_KEY: Optional[str] = None
    
    # Feature Flags
    AI_INSIGHTS_ENABLED: bool = True
    MONTHLY_FREE_CREDITS: int = 5



    # Email Settings
    MAIL_USERNAME: str = "apikey"
    MAIL_PASSWORD: str = "change-me"
    MAIL_FROM: str = "noreply@vyral-platform.com"
    MAIL_PORT: int = 587
    MAIL_SERVER: str = "smtp.sendgrid.net"
    MAIL_STARTTLS: bool = True
    MAIL_SSL_TLS: bool = False
    USE_CREDENTIALS: bool = True
    VALIDATE_CERTS: bool = True

    # Security
    ALLOWED_HOSTS: list = ["localhost", "127.0.0.1"]
    
    class Config:
        env_file = ".env"
        env_file_encoding = 'utf-8'
        case_sensitive = True
        extra = "ignore"  # Allow extra fields in .env without error
        
    def __init__(self, **kwargs):
        super().__init__(**kwargs)
        # Load from .env file explicitly if it exists
        import os
        from pathlib import Path
        env_path = Path(".env")
        if env_path.exists():
            from dotenv import load_dotenv
            load_dotenv(dotenv_path=env_path, override=True)
            # Re-read GEMINI_API_KEY from environment after loading .env
            if not self.GEMINI_API_KEY:
                self.GEMINI_API_KEY = os.getenv('GEMINI_API_KEY')
            if not self.YOUTUBE_API_KEY:
                self.YOUTUBE_API_KEY = os.getenv('YOUTUBE_API_KEY')
        
        # CRITICAL FIX: Enforce absolute paths to prevent CWD issues (e.g. running from api vs root)
        project_root = Path(__file__).resolve().parent.parent
        
        # 1. Fix Database URL
        if self.DATABASE_URL.startswith("sqlite:///./"):
            db_name = self.DATABASE_URL.replace("sqlite:///./", "")
            abs_db_path = project_root / db_name
            self.DATABASE_URL = f"sqlite:///{abs_db_path}"
            print(f"🔒 Resolved Absolute Database Path: {self.DATABASE_URL}")
            
        # 2. Fix Upload Directory
        if not self.UPLOAD_DIR.is_absolute():
            self.UPLOAD_DIR = project_root / self.UPLOAD_DIR
            print(f"📂 Resolved Absolute Upload Path: {self.UPLOAD_DIR}")


# Create settings instance
settings = Settings()

# Ensure upload directory exists
settings.UPLOAD_DIR.mkdir(parents=True, exist_ok=True)

# Validate critical settings on startup
def validate_settings():
    """Validate critical configuration and print helpful warnings"""
    print("\n" + "="*60)
    print("  Viral Video Optimizer - Configuration Check")
    print("="*60)
    
    # Check API Key
    if settings.GEMINI_API_KEY:
        key_preview = f"{settings.GEMINI_API_KEY[:10]}...{settings.GEMINI_API_KEY[-4:]}"
        print(f"  GEMINI_API_KEY: {key_preview}")
    else:
        print("! GEMINI_API_KEY: NOT SET")
        print("   AI features will be disabled!")
        print("   Get a free key at: https://aistudio.google.com/app/apikey")
    
    # Check database
    print(f"  DATABASE: {settings.DATABASE_URL}")
    
    # Check upload directory
    print(f"  UPLOAD_DIR: {settings.UPLOAD_DIR} (exists: {settings.UPLOAD_DIR.exists()})")
    
    # Check AI features
    if settings.AI_INSIGHTS_ENABLED:
        print(f"  AI_INSIGHTS: Enabled ({settings.MONTHLY_FREE_CREDITS} credits/month)")
    else:
        print("! AI_INSIGHTS: Disabled")
    
    print("="*60 + "\n")

# Run validation
validate_settings()
