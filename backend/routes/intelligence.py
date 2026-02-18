"""
Creator Intelligence API Routes

Endpoints for accessing creator intelligence and analytics.
"""

from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from datetime import datetime, timezone
from typing import Dict, Any

from backend.models.database import get_db, User
from backend.models.creator_intelligence import CreatorIntelligence
from backend.services.intelligence_engine import intelligence_engine
from backend.dependencies.auth import get_current_user

router = APIRouter(prefix="/intelligence", tags=["Creator Intelligence"])


@router.get("/", response_model=Dict[str, Any])
def get_creator_intelligence(
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """
    Get comprehensive creator intelligence.
    
    Returns all analytics including:
    - Growth forecasting
    - Posting optimization
    - Audience insights
    - Content clustering
    - Revenue projections
    - Risk detection
    - Strategic recommendations
    """
    # Get or compute intelligence
    intelligence = db.query(CreatorIntelligence).filter(
        CreatorIntelligence.user_id == current_user.id
    ).first()
    
    # If doesn't exist or outdated (>24 hours), recompute
    if not intelligence or (
        intelligence.last_updated and 
        (datetime.now(timezone.utc) - intelligence.last_updated.replace(tzinfo=timezone.utc)).days > 1
    ):
        intelligence = intelligence_engine.compute_creator_intelligence(db, current_user.id)
    
    return {
        "user_id": intelligence.user_id,
        "health_score": intelligence.health_score,
        "confidence_score": intelligence.confidence_score,
        "data_points_analyzed": intelligence.data_points_analyzed,
        
        "growth_forecasting": {
            "velocity": intelligence.growth_velocity,
            "acceleration": intelligence.growth_acceleration,
            "forecast_30d": intelligence.growth_forecast_30d,
            "forecast_60d": intelligence.growth_forecast_60d,
            "forecast_90d": intelligence.growth_forecast_90d,
            "scenarios": {
                "2x_posting": intelligence.scenario_2x_posting,
                "5x_posting": intelligence.scenario_5x_posting
            }
        },
        
        "posting_optimization": {
            "optimal_times": intelligence.optimal_posting_times,
            "frequency_recommendation": intelligence.posting_frequency_recommendation,
            "best_days": intelligence.best_posting_days,
            "worst_days": intelligence.worst_posting_days
        },
        
        "audience_intelligence": {
            "segments": intelligence.audience_segments,
            "engagement_patterns": intelligence.engagement_patterns,
            "watch_depth_distribution": intelligence.watch_depth_distribution,
            "peak_activity_hours": intelligence.peak_activity_hours
        },
        
        "content_intelligence": {
            "clusters": intelligence.content_clusters,
            "high_retention_formats": intelligence.high_retention_formats,
            "high_conversion_formats": intelligence.high_conversion_formats,
            "low_engagement_patterns": intelligence.low_engagement_patterns,
            "trending_types": intelligence.trending_content_types,
            "declining_types": intelligence.declining_content_types
        },
        
        "trend_alignment": {
            "score": intelligence.trend_alignment_score,
            "rising_trends_captured": intelligence.rising_trends_captured,
            "missed_opportunities": intelligence.missed_trend_opportunities,
            "timing_score": intelligence.trend_timing_score,
            "cultural_momentum": intelligence.cultural_momentum_score
        },
        
        "revenue_intelligence": {
            "projections": {
                "30d": intelligence.revenue_projection_30d,
                "60d": intelligence.revenue_projection_60d,
                "90d": intelligence.revenue_projection_90d
            },
            "metrics": {
                "estimated_rpm": intelligence.estimated_rpm,
                "sponsorship_potential": intelligence.sponsorship_potential_score,
                "affiliate_likelihood": intelligence.affiliate_conversion_likelihood,
                "product_placement_fit": intelligence.product_placement_fit_score,
                "direct_offer_readiness": intelligence.direct_offer_readiness
            },
            "monetization_readiness": intelligence.monetization_readiness,
            "recommended_strategy": intelligence.recommended_monetization_strategy,
            "growth_potential": intelligence.revenue_growth_potential
        },
        
        "risk_detection": {
            "signals": intelligence.risk_signals,
            "risks": {
                "content_fatigue": intelligence.content_fatigue_risk,
                "engagement_decline": intelligence.engagement_decline_risk,
                "audience_churn": intelligence.audience_churn_risk,
                "overposting": intelligence.overposting_risk,
                "underposting": intelligence.underposting_risk,
                "trend_misalignment": intelligence.trend_misalignment_risk
            }
        },
        
        "strategic_recommendations": {
            "immediate_actions": intelligence.immediate_actions,
            "weekly_strategy": intelligence.weekly_strategy,
            "monthly_goals": intelligence.monthly_goals,
            "biggest_opportunity": intelligence.biggest_opportunity,
            "biggest_threat": intelligence.biggest_threat,
            "competitive_advantage": intelligence.competitive_advantage
        },
        
        "last_updated": intelligence.last_updated.isoformat() if intelligence.last_updated else None
    }

@router.delete("/reset")
def reset_intelligence(
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """
    Reset creator intelligence.
    
    Deletes current intelligence data.
    """
    try:
        db.query(CreatorIntelligence).filter(
            CreatorIntelligence.user_id == current_user.id
        ).delete()
        db.commit()
        return {"message": "Intelligence reset successfully"}
    except Exception as e:
        db.rollback()
        raise HTTPException(status_code=500, detail=str(e))


@router.get("/growth-forecast")
def get_growth_forecast(
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """Get growth forecasting data only."""
    intelligence = db.query(CreatorIntelligence).filter(
        CreatorIntelligence.user_id == current_user.id
    ).first()
    
    if not intelligence:
        intelligence = intelligence_engine.compute_creator_intelligence(db, current_user.id)
    
    return {
        "velocity": intelligence.growth_velocity,
        "acceleration": intelligence.growth_acceleration,
        "forecast_30d": intelligence.growth_forecast_30d,
        "forecast_60d": intelligence.growth_forecast_60d,
        "forecast_90d": intelligence.growth_forecast_90d
    }


@router.get("/posting-optimization")
def get_posting_optimization(
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """Get posting optimization recommendations."""
    intelligence = db.query(CreatorIntelligence).filter(
        CreatorIntelligence.user_id == current_user.id
    ).first()
    
    if not intelligence:
        intelligence = intelligence_engine.compute_creator_intelligence(db, current_user.id)
    
    return {
        "optimal_times": intelligence.optimal_posting_times,
        "frequency_recommendation": intelligence.posting_frequency_recommendation,
        "best_days": intelligence.best_posting_days,
        "worst_days": intelligence.worst_posting_days
    }


@router.get("/revenue-projection")
def get_revenue_projection(
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """Get revenue projections."""
    intelligence = db.query(CreatorIntelligence).filter(
        CreatorIntelligence.user_id == current_user.id
    ).first()
    
    if not intelligence:
        intelligence = intelligence_engine.compute_creator_intelligence(db, current_user.id)
    
    return {
        "30d": intelligence.revenue_projection_30d,
        "60d": intelligence.revenue_projection_60d,
        "90d": intelligence.revenue_projection_90d,
        "monetization_readiness": intelligence.monetization_readiness,
        "recommended_strategy": intelligence.recommended_monetization_strategy
    }


@router.get("/risk-assessment")
def get_risk_assessment(
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """Get risk assessment and health score."""
    intelligence = db.query(CreatorIntelligence).filter(
        CreatorIntelligence.user_id == current_user.id
    ).first()
    
    if not intelligence:
        intelligence = intelligence_engine.compute_creator_intelligence(db, current_user.id)
    
    return {
        "health_score": intelligence.health_score,
        "risk_signals": intelligence.risk_signals,
        "risks": {
            "content_fatigue": intelligence.content_fatigue_risk,
            "engagement_decline": intelligence.engagement_decline_risk,
            "audience_churn": intelligence.audience_churn_risk,
            "overposting": intelligence.overposting_risk,
            "underposting": intelligence.underposting_risk,
            "trend_misalignment": intelligence.trend_misalignment_risk
        }
    }
