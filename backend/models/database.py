"""
Database Models and Configuration

SQLAlchemy models for users, videos, and analyses.
"""

from datetime import datetime
from sqlalchemy import Column, Integer, String, Float, DateTime, ForeignKey, Text, JSON, Boolean
from sqlalchemy.ext.declarative import declarative_base
from sqlalchemy.orm import relationship, sessionmaker
from sqlalchemy import create_engine
from backend.config import settings

Base = declarative_base()


class User(Base):
    """User account model."""
    __tablename__ = "users"
    
    id = Column(Integer, primary_key=True, index=True)
    email = Column(String(255), unique=True, index=True, nullable=False)
    password_hash = Column(String(255), nullable=False)
    full_name = Column(String(255), nullable=True)
    gender = Column(String(50), nullable=True, default="neutral") # male, female, neutral
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    
    # Relationships
    videos = relationship("Video", back_populates="user", cascade="all, delete-orphan")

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
    """Video analysis results model - Premium Intelligence Engine."""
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
    re_edit_suggestions = Column(JSON) # List of suggestions/manual edits
    
    ai_insights_requested = Column(Boolean, default=False)
    ai_insights_ready = Column(Boolean, default=False)
    
    # ========== PREMIUM INTELLIGENCE LAYERS ==========
    
    # 1. VIDEO TRANSCRIPTION
    transcript = Column(Text)  # Full video transcript from speech-to-text
    transcript_confidence = Column(Float)  # Transcription accuracy score
    transcript_data = Column(JSON)  # Timed segments: [{start: float, end: float, text: string}]
    
    # 2. HOOK INTELLIGENCE
    hook_analysis = Column(JSON)  # {first_3_seconds: {}, visual_attention: {}, audio_hook: {}}
    scroll_stop_probability = Column(Float)  # 0-100 score
    hook_pattern_match = Column(JSON)  # Comparison against viral hooks database
    hook_rewrite_suggestions = Column(JSON)  # List of improved hook alternatives
    
    # 3. RETENTION PREDICTION MODEL
    retention_prediction = Column(JSON)  # Second-by-second predicted retention curve
    drop_off_moments = Column(JSON)  # List of {timestamp, probability, reason}
    scroll_risk_segments = Column(JSON)  # High-risk segments with timestamps
    energy_level_tracking = Column(JSON)  # Energy progression throughout video
    
    # 4. VIRAL PROBABILITY ENGINE
    viral_probability = Column(Float)  # 0-100 composite score
    viral_factors = Column(JSON)  # {hook: 30%, emotion: 25%, trend: 20%, platform: 15%, structure: 10%}
    
    # 5. PSYCHOLOGICAL TRIGGER DETECTION
    psychological_triggers = Column(JSON)  # List of detected triggers with timestamps
    # Example: [{type: "curiosity_loop", timestamp: 5.2, strength: 85}, ...]
    
    # 6. EMOTIONAL & SENTIMENT MAPPING
    emotional_progression = Column(JSON)  # Emotion graph data: {joy: [], surprise: [], anger: [], ...}
    emotion_intensity = Column(JSON)  # Intensity scores per emotion (0-100)
    sentiment_shifts = Column(JSON)  # Polarity changes: [{timestamp, from, to, trigger}, ...]
    
    # 7. CONTENT PATTERN CLASSIFICATION
    content_pattern = Column(String)  # story-driven, authority-based, shock-value, educational, trend-remix, hybrid
    pattern_confidence = Column(Float)  # How confident we are in the classification
    pattern_characteristics = Column(JSON)  # Detailed breakdown of pattern elements
    
    # 8. PLATFORM-SPECIFIC OPTIMIZATION
    platform_scores = Column(JSON)  # {tiktok: {score, alignment, compatibility}, youtube_shorts: {...}, instagram_reels: {...}}
    optimal_platform = Column(String)  # Best platform for this content
    platform_recommendations = Column(JSON)  # Platform-specific improvement suggestions
    
    # 9. TIMESTAMP-LEVEL IMPROVEMENTS
    timestamp_improvements = Column(JSON)  # [{second: 12, issue: "energy drop", suggestion: "...", rewrite: "..."}]
    weak_segments = Column(JSON)  # Segments that need improvement
    energy_alerts = Column(JSON)  # Moments where energy drops significantly
    
    # 10. MONETIZATION POTENTIAL SCORING
    monetization_score = Column(Float)  # 0-100 overall monetization potential
    brand_friendliness = Column(Float)  # 0-100 how brand-safe the content is
    conversion_potential = Column(Float)  # 0-100 likelihood of driving conversions
    audience_monetization_depth = Column(JSON)  # Analysis of audience monetization readiness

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


def auto_migrate():
    """
    Auto-migrate SQLite databases by adding any missing columns.
    
    SQLAlchemy's create_all() only creates missing TABLES, not missing COLUMNS.
    This function inspects each model table and adds any columns that exist
    in the model but not in the actual database — preventing 'no such column' errors.
    """
    if 'sqlite' not in settings.DATABASE_URL:
        return  # Only needed for SQLite; PostgreSQL should use Alembic
    
    import sqlite3
    from sqlalchemy import inspect as sa_inspect
    
    db_path = settings.DATABASE_URL.replace('sqlite:///', '')
    if not db_path:
        return
    
    try:
        conn = sqlite3.connect(db_path)
        cursor = conn.cursor()
        
        inspector = sa_inspect(engine)
        
        for table in Base.metadata.sorted_tables:
            table_name = table.name
            
            # Get existing columns in the actual DB
            try:
                cursor.execute(f"PRAGMA table_info({table_name})")
                existing_cols = {row[1] for row in cursor.fetchall()}
            except Exception:
                continue  # Table doesn't exist yet, create_all will handle it
            
            if not existing_cols:
                continue
            
            # Check each model column
            for col in table.columns:
                if col.name not in existing_cols:
                    # Map SQLAlchemy types to SQLite types
                    col_type = str(col.type)
                    if 'INT' in col_type.upper():
                        sqlite_type = 'INTEGER'
                    elif 'FLOAT' in col_type.upper():
                        sqlite_type = 'REAL'
                    elif 'BOOL' in col_type.upper():
                        sqlite_type = 'INTEGER'
                    elif 'JSON' in col_type.upper():
                        sqlite_type = 'TEXT'
                    else:
                        sqlite_type = 'TEXT'
                    
                    try:
                        cursor.execute(f"ALTER TABLE {table_name} ADD COLUMN {col.name} {sqlite_type}")
                        print(f"  ✅ Auto-migrated: {table_name}.{col.name} ({sqlite_type})")
                    except sqlite3.OperationalError as e:
                        if 'duplicate column' not in str(e).lower():
                            print(f"  ⚠️ Migration warning for {table_name}.{col.name}: {e}")
        
        conn.commit()
        conn.close()
    except Exception as e:
        print(f"  ⚠️ Auto-migration skipped: {e}")


def init_db():
    """Initialize database tables and auto-migrate missing columns."""
    # Import Phase 2, 3, and 4 models to register them with Base
    from backend.models.creator_intelligence import CreatorIntelligence, PerformanceBenchmark, ContentCluster
    from backend.models.ai_coach import AICoachMemory, AIChatMessage, StrategicRoadmap
    from backend.models.trends import GlobalTrend, ViralHook, NicheMasterclass
    
    Base.metadata.create_all(bind=engine)
    auto_migrate()
    print("Database initialized")


if __name__ == "__main__":
    # Create tables when run directly
    init_db()
