"""
Global Trends & Discovery Models

Stores global market intelligence, trending hooks, and cross-platform arbitrage opportunities.
"""

from datetime import datetime
from sqlalchemy import Column, Integer, String, Float, DateTime, ForeignKey, Text, JSON, Boolean
from sqlalchemy.orm import relationship
from backend.models.database import Base


class GlobalTrend(Base):
    """
    Global Trend Data
    
    Stores real-time trending topics, hashtags, and sounds from all platforms.
    """
    __tablename__ = "global_trends"
    
    id = Column(Integer, primary_key=True, index=True)
    platform = Column(String, index=True)  # "tiktok", "youtube", "instagram"
    trend_type = Column(String, index=True)  # "hashtag", "topic", "sound", "challenge"
    
    name = Column(String, index=True)
    slug = Column(String, index=True)
    
    # Metrics
    velocity = Column(Float)  # Growth % in last 24h
    engagement_rate = Column(Float)
    total_posts = Column(Integer)
    
    # Intelligence
    sentiment = Column(String)  # "positive", "hype", "controversial"
    lifecycle_stage = Column(String)  # "emerging", "exploding", "mature", "fading"
    saturation_score = Column(Float)  # 0-100
    
    # Niche classification
    primary_niche = Column(String, index=True)
    secondary_niches = Column(JSON)
    
    # Arbitrage
    is_exploding_elsewhere = Column(Boolean, default=False)
    platform_gaps = Column(JSON)  # Platforms where this trend is NOT yet saturated
    
    last_updated = Column(DateTime, default=datetime.utcnow)
    created_at = Column(DateTime, default=datetime.utcnow)
    
    def __repr__(self):
        return f"<GlobalTrend(name={self.name}, platform={self.platform})>"


class ViralHook(Base):
    """
    Viral Hook Library
    
    Stores successful hook structures extracted from trending videos.
    """
    __tablename__ = "viral_hooks"
    
    id = Column(Integer, primary_key=True, index=True)
    
    structure = Column(String)  # The generalized pattern
    example_text = Column(String)
    hook_type = Column(String, index=True)  # "negative_constraint", "visual_shock", etc.
    
    # Performance
    avg_viral_score = Column(Float)
    efficiency_score = Column(Float)  # Views per follower ratio
    
    # AI Metadata
    why_it_works = Column(Text)
    visual_instructions = Column(String)
    audio_type_needed = Column(String)
    
    # Source
    source_trend_id = Column(Integer, ForeignKey("global_trends.id"))
    niche = Column(String, index=True)
    
    created_at = Column(DateTime, default=datetime.utcnow)
    
    def __repr__(self):
        return f"<ViralHook(type={self.hook_type}, niche={self.niche})>"


class NicheMasterclass(Base):
    """
    Niche Masterclass Data
    
    Stores detailed blueprints for specific niches.
    """
    __tablename__ = "niche_masterclasses"
    
    id = Column(Integer, primary_key=True, index=True)
    niche_name = Column(String, unique=True, index=True)
    
    # Strategy
    current_meta = Column(Text)  # What's working in the niche NOW
    winning_formats = Column(JSON)
    suggested_video_duration = Column(String)
    
    # Keywords & Hashtags
    core_hashtags = Column(JSON)
    unexploited_keywords = Column(JSON)
    
    # Competitive
    top_competitors = Column(JSON)
    barrier_to_entry = Column(String)
    
    last_updated = Column(DateTime, default=datetime.utcnow)
    
    def __repr__(self):
        return f"<NicheMasterclass(niche={self.niche_name})>"
