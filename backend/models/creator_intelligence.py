"""
Creator Intelligence Database Models

Advanced analytics and intelligence models for creator growth tracking.
"""

from datetime import datetime
from sqlalchemy import Column, Integer, String, Float, DateTime, ForeignKey, Text, JSON, Boolean
from sqlalchemy.orm import relationship
from backend.models.database import Base


class CreatorIntelligence(Base):
    """
    Creator Intelligence Model
    
    Stores comprehensive intelligence data for each creator including:
    - Growth forecasting
    - Posting optimization
    - Audience insights
    - Competitive analysis
    - Content clustering
    - Revenue projections
    - Risk signals
    """
    __tablename__ = "creator_intelligence"
    
    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id", ondelete="CASCADE"), nullable=False, unique=True)
    
    # ========== GROWTH FORECASTING ==========
    growth_forecast_30d = Column(JSON)  # {views: {min, max, likely}, engagement: {...}, followers: {...}}
    growth_forecast_60d = Column(JSON)
    growth_forecast_90d = Column(JSON)
    growth_velocity = Column(Float)  # Current growth rate (% per week)
    growth_acceleration = Column(Float)  # Change in growth rate
    
    # Scenario modeling
    scenario_2x_posting = Column(JSON)  # What if posting 2x per week
    scenario_5x_posting = Column(JSON)  # What if posting 5x per week
    scenario_optimal_timing = Column(JSON)  # What if posting at optimal times
    
    # ========== POSTING OPTIMIZATION ==========
    optimal_posting_times = Column(JSON)  # [{day: "Monday", hour: 18, score: 95}, ...]
    posting_frequency_recommendation = Column(String)  # "3-4 times per week"
    best_posting_days = Column(JSON)  # ["Monday", "Wednesday", "Friday"]
    worst_posting_days = Column(JSON)  # ["Saturday", "Sunday"]
    
    # Historical performance by time
    performance_by_hour = Column(JSON)  # {0: {avg_views, avg_engagement}, 1: {...}, ...}
    performance_by_day = Column(JSON)  # {Monday: {...}, Tuesday: {...}, ...}
    
    # ========== AUDIENCE INTELLIGENCE ==========
    audience_segments = Column(JSON)  # [{name: "Super Fans", size: 1200, characteristics: {...}}, ...]
    engagement_patterns = Column(JSON)  # {immediate_engagers: 30%, delayed_engagers: 50%, ...}
    watch_depth_distribution = Column(JSON)  # {0-25%: 20%, 25-50%: 30%, 50-75%: 30%, 75-100%: 20%}
    
    # Audience behavior
    peak_activity_hours = Column(JSON)  # [18, 19, 20, 21]
    audience_timezone_distribution = Column(JSON)  # {EST: 40%, PST: 30%, ...}
    content_preference_patterns = Column(JSON)  # {educational: 60%, entertainment: 80%, ...}
    
    # ========== COMPETITIVE INTELLIGENCE ==========
    competitor_analysis = Column(JSON)  # [{competitor_id, growth_rate, content_overlap, ...}, ...]
    relative_growth_velocity = Column(Float)  # Your growth vs competitor average
    differentiation_score = Column(Float)  # 0-100, how unique your content is
    competitive_gaps = Column(JSON)  # Opportunities competitors aren't exploiting
    market_saturation_level = Column(Float)  # 0-100, how saturated your niche is
    
    # ========== CONTENT INTELLIGENCE ==========
    content_clusters = Column(JSON)  # [{cluster_name, videos, avg_performance, characteristics}, ...]
    high_retention_formats = Column(JSON)  # Formats that keep viewers watching
    high_conversion_formats = Column(JSON)  # Formats that drive action
    low_engagement_patterns = Column(JSON)  # What's not working
    fatigue_inducing_content = Column(JSON)  # Content causing audience fatigue
    
    # Content performance trends
    trending_content_types = Column(JSON)  # What's working now
    declining_content_types = Column(JSON)  # What's losing effectiveness
    
    # ========== TREND ALIGNMENT ==========
    trend_alignment_score = Column(Float)  # 0-100, how aligned with current trends
    rising_trends_captured = Column(JSON)  # Trends you're riding
    missed_trend_opportunities = Column(JSON)  # Trends you should jump on
    trend_timing_score = Column(Float)  # How well you time trend adoption
    cultural_momentum_score = Column(Float)  # Alignment with cultural shifts
    
    # ========== REVENUE INTELLIGENCE ==========
    revenue_projection_30d = Column(JSON)  # {min, max, likely, breakdown}
    revenue_projection_60d = Column(JSON)
    revenue_projection_90d = Column(JSON)
    
    # Monetization metrics
    estimated_rpm = Column(Float)  # Revenue per 1000 views
    sponsorship_potential_score = Column(Float)  # 0-100
    affiliate_conversion_likelihood = Column(Float)  # 0-100
    product_placement_fit_score = Column(Float)  # 0-100
    direct_offer_readiness = Column(Float)  # 0-100
    
    # Revenue optimization
    monetization_readiness = Column(Float)  # 0-100, overall monetization readiness
    recommended_monetization_strategy = Column(String)  # "sponsorships", "affiliates", "products", etc.
    revenue_growth_potential = Column(Float)  # Potential revenue increase %
    
    # ========== RISK DETECTION ==========
    risk_signals = Column(JSON)  # [{type, severity, description, recommendation}, ...]
    health_score = Column(Float)  # 0-100, overall channel health
    
    # Specific risks
    content_fatigue_risk = Column(Float)  # 0-100
    engagement_decline_risk = Column(Float)  # 0-100
    audience_churn_risk = Column(Float)  # 0-100
    overposting_risk = Column(Float)  # 0-100
    underposting_risk = Column(Float)  # 0-100
    trend_misalignment_risk = Column(Float)  # 0-100
    
    # ========== STRATEGIC RECOMMENDATIONS ==========
    immediate_actions = Column(JSON)  # Top 3 actions to take now
    weekly_strategy = Column(JSON)  # Recommended weekly plan
    monthly_goals = Column(JSON)  # Recommended monthly objectives
    
    # Strategic insights
    biggest_opportunity = Column(Text)  # Single biggest growth opportunity
    biggest_threat = Column(Text)  # Single biggest risk
    competitive_advantage = Column(Text)  # Your unique strength
    
    # ========== METADATA ==========
    last_updated = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    analysis_version = Column(String, default="v1.0")
    data_points_analyzed = Column(Integer)  # Number of videos analyzed
    confidence_score = Column(Float)  # 0-100, confidence in predictions
    
    # Relationships
    user = relationship("User", backref="intelligence")
    
    def __repr__(self):
        return f"<CreatorIntelligence(user_id={self.user_id}, health_score={self.health_score})>"


class PerformanceBenchmark(Base):
    """
    Performance Benchmarks
    
    Stores industry benchmarks for comparison.
    """
    __tablename__ = "performance_benchmarks"
    
    id = Column(Integer, primary_key=True, index=True)
    niche = Column(String, index=True)  # "fitness", "tech", "comedy", etc.
    platform = Column(String, index=True)  # "tiktok", "youtube_shorts", "instagram_reels"
    
    # Engagement benchmarks
    avg_view_count = Column(Float)
    avg_like_rate = Column(Float)  # Likes per view
    avg_comment_rate = Column(Float)  # Comments per view
    avg_share_rate = Column(Float)  # Shares per view
    avg_retention_rate = Column(Float)  # % of video watched
    
    # Growth benchmarks
    avg_follower_growth_rate = Column(Float)  # % per month
    avg_posting_frequency = Column(Float)  # Posts per week
    
    # Monetization benchmarks
    avg_rpm = Column(Float)  # Revenue per 1000 views
    avg_sponsorship_rate = Column(Float)  # $ per 1000 followers
    
    # Metadata
    sample_size = Column(Integer)  # Number of creators in benchmark
    last_updated = Column(DateTime, default=datetime.utcnow)
    
    def __repr__(self):
        return f"<PerformanceBenchmark(niche={self.niche}, platform={self.platform})>"


class ContentCluster(Base):
    """
    Content Clusters
    
    AI-identified content patterns and clusters.
    """
    __tablename__ = "content_clusters"
    
    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id", ondelete="CASCADE"), nullable=False)
    
    cluster_name = Column(String)  # "High-Retention Educational", "Viral Hooks", etc.
    cluster_type = Column(String)  # "high_performance", "low_performance", "experimental"
    
    # Cluster characteristics
    video_count = Column(Integer)
    avg_viral_probability = Column(Float)
    avg_retention = Column(Float)
    avg_engagement_rate = Column(Float)
    
    # Pattern identification
    common_characteristics = Column(JSON)  # Shared traits
    success_factors = Column(JSON)  # What makes this cluster work
    
    # Videos in cluster
    video_ids = Column(JSON)  # List of video IDs in this cluster
    
    # Recommendations
    should_replicate = Column(Boolean)  # Should creator make more like this?
    optimization_suggestions = Column(JSON)
    
    created_at = Column(DateTime, default=datetime.utcnow)
    
    def __repr__(self):
        return f"<ContentCluster(name={self.cluster_name}, videos={self.video_count})>"
