"""
Database Models and Configuration

SQLAlchemy models for users, videos, and analyses.
"""

from datetime import datetime
from sqlalchemy import Column, Integer, String, Float, DateTime, ForeignKey, Text, JSON, Boolean
from sqlalchemy.ext.declarative import declarative_base
from sqlalchemy.orm import relationship, sessionmaker
from sqlalchemy import create_engine
from api.config import settings

Base = declarative_base()


class User(Base):
    """User account model."""
    __tablename__ = "users"
    
    id = Column(Integer, primary_key=True, index=True)
    email = Column(String(255), unique=True, index=True, nullable=False)
    password_hash = Column(String(255), nullable=False)
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    
    # Relationships
    videos = relationship("Video", back_populates="user", cascade="all, delete-orphan")

    # AI credits (free tier gets 5/month)
    ai_credits = Column(Integer, default=50)
    ai_credits_used_total = Column(Integer, default=0)
    # AI credits (free tier gets 5/month)
    ai_credits = Column(Integer, default=50)
    ai_credits_used_total = Column(Integer, default=0)
    last_credit_reset = Column(DateTime, default=datetime.utcnow)
    
    # Security / Verification - REMOVED to match DB schema
    # is_active = Column(Boolean, default=True)
    # is_verified = Column(Boolean, default=False)
    
    def reset_monthly_credits(self):
        """Reset credits on first of month"""
        now = datetime.utcnow()
        if self.last_credit_reset.month != now.month:
            self.ai_credits = 5  # Free tier amount
            self.last_credit_reset = now

    def __repr__(self):
        return f"<User(id={self.id}, email={self.email})>"


class Video(Base):
    """Uploaded video model."""
    __tablename__ = "videos"
    
    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id", ondelete="CASCADE"), nullable=False)
    filename = Column(String(255), nullable=False)
    file_path = Column(String(500), nullable=False)
    file_size = Column(Integer)
    duration = Column(Float)
    status = Column(String(50), default="pending")  # pending, processing, completed, failed
    error_message = Column(Text, nullable=True)
    created_at = Column(DateTime, default=datetime.utcnow)
    
    # New metadata fields for Enhanced Analysis
    video_category = Column(String(50))
    video_niche = Column(String(50))
    target_platform = Column(String(50))
    user_caption = Column(Text)
    
    # Relationships
    user = relationship("User", back_populates="videos")
    analysis = relationship("Analysis", back_populates="video", uselist=False, cascade="all, delete-orphan")
    
    def __repr__(self):
        return f"<Video(id={self.id}, filename={self.filename}, status={self.status})>"


class Analysis(Base):
    """Video analysis results model."""
    __tablename__ = "analyses"
    
    id = Column(Integer, primary_key=True, index=True)
    video_id = Column(Integer, ForeignKey("videos.id", ondelete="CASCADE"), nullable=False, unique=True)
    overall_score = Column(Float)
    hook_score = Column(Float)
    pacing_score = Column(Float)
    caption_score = Column(Float)
    viral_prediction = Column(String(100))
    recommendations = Column(JSON)  # List of recommendation strings
    analysis_metadata = Column(JSON)  # Additional analysis data (renamed from metadata)
    created_at = Column(DateTime, default=datetime.utcnow)
    
    # Enhanced scores
    audio_score = Column(Float, default=0.0)
    emotion_score = Column(Float, default=0.0)
    trend_alignment_score = Column(Float, default=0.0)
    
    # Predictions
    confidence_score = Column(Integer, default=0)
    predicted_view_range = Column(String(50))
    
    ai_insights_requested = Column(Boolean, default=False)
    ai_insights_ready = Column(Boolean, default=False)

    # Relationships
    video = relationship("Video", back_populates="analysis")
    ai_insight = relationship("AIInsight", back_populates="analysis", uselist=False, cascade="all, delete-orphan")
    
    def __repr__(self):
        return f"<Analysis(id={self.id}, video_id={self.video_id}, overall_score={self.overall_score})>"


class ViralPattern(Base):
    __tablename__ = "viral_patterns"
    
    id = Column(Integer, primary_key=True, index=True)
    platform = Column(String)  # 'tiktok', 'instagram', 'youtube_shorts'
    video_id = Column(String, unique=True)
    category = Column(String, index=True)
    niche = Column(String, index=True) # Added niche support
    
    # Performance metrics
    views = Column(Integer)
    likes = Column(Integer)
    engagement_rate = Column(Float)
    
    # Video characteristics (from manual analysis)
    duration = Column(Float)
    hook_type = Column(String)
    avg_cuts_per_sec = Column(Float)
    has_face_in_hook = Column(Boolean)
    has_text_overlay = Column(Boolean)
    
    # Audio patterns
    has_music = Column(Boolean, default=False)
    has_speech = Column(Boolean, default=False)
    is_trending_audio = Column(Boolean, default=False)
    
    # Posting metadata
    posted_hour = Column(Integer)
    posted_day_of_week = Column(String(20))
    video_url = Column(String(500))
    
    # Hashtags
    hashtags_used = Column(JSON)  # List of hashtags
    hashtag_count = Column(Integer)
    
    # Metadata
    manually_curated = Column(Boolean, default=False)
    user_contributed = Column(Boolean, default=False)
    created_at = Column(DateTime, default=datetime.utcnow)
    notes = Column(Text)  # Why this video went viral


class AIInsight(Base):
    __tablename__ = "ai_insights"
    
    id = Column(Integer, primary_key=True)
    analysis_id = Column(Integer, ForeignKey('analyses.id', ondelete='CASCADE'), unique=True)
    model_used = Column(String, default='gemini-1.5-flash')
    
    # AI analysis results
    semantic_analysis = Column(Text)
    hook_evaluation = Column(JSON)
    recommendations = Column(JSON)
    content_quality_score = Column(Float)
    trend_alignment = Column(Text)
    
    # Metadata
    created_at = Column(DateTime, default=datetime.utcnow)
    raw_response = Column(JSON)
    
    # Relationships
    analysis = relationship("Analysis", back_populates="ai_insight")



# Database engine and session
engine = create_engine(settings.DATABASE_URL, echo=settings.DEBUG)
SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)


def get_db():
    """
    Dependency for getting database session.
    
    Usage:
        @app.get("/endpoint")
        def endpoint(db: Session = Depends(get_db)):
            ...
    """
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()


def init_db():
    """Initialize database tables."""
    Base.metadata.create_all(bind=engine)
    print("Database tables created successfully")


if __name__ == "__main__":
    # Create tables when run directly
    init_db()
