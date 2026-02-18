"""
VEYRAL Premium API Routes

Endpoints for premium video analysis using all 5 VEYRAL frameworks.
Includes credit management and subscription handling.
"""

from fastapi import APIRouter, Depends, HTTPException, BackgroundTasks
from sqlalchemy.orm import Session
from sqlalchemy import func, desc
from pydantic import BaseModel, Field
from typing import Optional, List, Dict, Any
from datetime import datetime
import os
import asyncio
import json

from backend.models.database import get_db, User, Video, Analysis, AIInsight
from backend.dependencies.auth import get_current_user
from backend.services.veyral_core import VeyralCore, VeyralQuick
from backend.config import settings

router = APIRouter(prefix="/veyral", tags=["VEYRAL Premium"])


# ==================== REQUEST/RESPONSE MODELS ====================

class CompleteAnalysisRequest(BaseModel):
    """Request for complete VEYRAL analysis (all 5 frameworks)."""
    video_id: int
    niche: str = Field(..., description="Content niche (e.g., 'fitness', 'cooking', 'tech')")
    platform: str = Field(..., description="Platform: tiktok, instagram, or youtube_shorts")
    caption: Optional[str] = Field("", description="Current video caption")
    hashtags: Optional[List[str]] = Field([], description="Current hashtags")

class QuickAnalysisRequest(BaseModel):
    """Request for single-framework analysis (1 credit)."""
    video_id: int
    niche: str
    platform: str
    analysis_type: str = Field(..., description="hook, retention, viral_dna, algorithm, or competitive")
    caption: Optional[str] = ""
    hashtags: Optional[List[str]] = []

class VeyralAnalysisResponse(BaseModel):
    """Response containing VEYRAL analysis results."""
    success: bool
    message: str
    analysis_id: Optional[int] = None
    credits_used: int
    credits_remaining: int
    analysis_data: Optional[Dict[str, Any]] = None


# ==================== HELPER FUNCTIONS ====================

def check_credits(user: User, credits_needed: int, db: Session) -> None:
    """Check if user has enough credits."""
    now = datetime.utcnow()
    if user.last_credit_reset:
        if user.last_credit_reset.month != now.month or user.last_credit_reset.year != now.year:
            user.ai_credits = settings.MONTHLY_FREE_CREDITS
            user.last_credit_reset = now
            db.commit()
    
    if user.ai_credits < credits_needed:
        raise HTTPException(
            status_code=402,
            detail={
                "error": "Insufficient credits",
                "credits_needed": credits_needed,
                "credits_available": user.ai_credits,
                "message": f"You need {credits_needed} credits but only have {user.ai_credits}. Upgrade to Pro for 50 credits/month!"
            }
        )

def deduct_credits(user: User, credits: int, db: Session) -> None:
    """Deduct credits from user account."""
    user.ai_credits -= credits
    user.ai_credits_used_total += credits
    db.commit()

def get_video_or_404(video_id: int, user_id: int, db: Session) -> Video:
    """Get video by ID and verify ownership."""
    video = db.query(Video).filter(Video.id == video_id, Video.user_id == user_id).first()
    if not video:
        raise HTTPException(status_code=404, detail="Video not found")
    if not os.path.exists(video.file_path):
        raise HTTPException(status_code=404, detail="Video file not found")
    return video


# ==================== ENDPOINTS ====================

@router.post("/analyze/complete", response_model=VeyralAnalysisResponse)
async def complete_veyral_analysis(
    request: CompleteAnalysisRequest,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """Complete VEYRAL Premium Analysis - All 5 frameworks. Cost: 5 credits"""
    
    CREDITS_NEEDED = 5
    check_credits(current_user, CREDITS_NEEDED, db)
    video = get_video_or_404(request.video_id, current_user.id, db)
    
    try:
        veyral = VeyralCore()
        analysis_results = await veyral.complete_analysis(
            video_path=video.file_path,
            niche=request.niche,
            platform=request.platform,
            duration=video.duration or 30.0,
            caption=request.caption,
            hashtags=request.hashtags
        )
        
        # Store results
        ai_insight = db.query(AIInsight).filter(AIInsight.analysis_id == video.analysis.id).first()
        if not ai_insight:
            ai_insight = AIInsight(analysis_id=video.analysis.id, model_used='veyral-core-v1')
            db.add(ai_insight)
        
        ai_insight.raw_response = analysis_results
        ai_insight.content_quality_score = float(analysis_results.get('vrs', {}).get('overall', 0))
        
        # Update main Analysis record
        video.analysis.ai_insights_ready = True
        video.analysis.overall_score = float(analysis_results.get('vrs', {}).get('overall', 0))
        video.analysis.hook_score = float(analysis_results.get('hook_intelligence', {}).get('score', 0))
        video.analysis.pacing_score = float(analysis_results.get('retention_engineering', {}).get('score', 0))
        video.analysis.caption_score = float(analysis_results.get('algorithm_optimization', {}).get('score', 0))
        video.analysis.audio_score = float(analysis_results.get('competitive_intelligence', {}).get('score', 0))
        video.analysis.trend_alignment_score = float(analysis_results.get('viral_dna', {}).get('score', 0))
        
        # Repair suggestions
        video.analysis.re_edit_suggestions = analysis_results.get('retention_engineering', {}).get('re_edit_suggestions', [])
        video.analysis.analysis_metadata = analysis_results
        
        db.commit()
        deduct_credits(current_user, CREDITS_NEEDED, db)
        
        return VeyralAnalysisResponse(
            success=True,
            message="Complete VEYRAL analysis finished",
            analysis_id=ai_insight.id,
            credits_used=CREDITS_NEEDED,
            credits_remaining=current_user.ai_credits,
            analysis_data=analysis_results
        )
        
    except Exception as e:
        import traceback
        traceback.print_exc()
        raise HTTPException(status_code=500, detail=f"Analysis failed: {str(e)}")


@router.post("/analyze/quick", response_model=VeyralAnalysisResponse)
async def quick_veyral_analysis(
    request: QuickAnalysisRequest,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """Quick VEYRAL Analysis - Single framework. Cost: 1 credit"""
    
    CREDITS_NEEDED = 1
    valid_types = ['hook', 'retention', 'viral_dna', 'algorithm', 'competitive']
    
    if request.analysis_type not in valid_types:
        raise HTTPException(status_code=400, detail=f"Invalid analysis_type: {request.analysis_type}")
    
    check_credits(current_user, CREDITS_NEEDED, db)
    video = get_video_or_404(request.video_id, current_user.id, db)
    
    try:
        veyral_quick = VeyralQuick()
        
        if request.analysis_type == 'hook':
            results = await veyral_quick.hook_only(video.file_path, request.niche, request.platform)
        elif request.analysis_type == 'retention':
            results = await veyral_quick.retention_only(video.file_path, video.duration or 30.0, request.niche, request.platform)
        elif request.analysis_type == 'viral_dna':
            results = await veyral_quick.viral_dna_only(video.file_path, request.niche, request.platform)
        elif request.analysis_type == 'algorithm':
            results = await veyral_quick.algorithm_only(video.file_path, request.platform, request.niche, request.caption, request.hashtags)
        else:
            results = await veyral_quick.competitive_only(video.file_path, request.niche, request.platform)
        
        # Store results
        ai_insight = db.query(AIInsight).filter(AIInsight.analysis_id == video.analysis.id).first()
        if not ai_insight:
            ai_insight = AIInsight(analysis_id=video.analysis.id, model_used=f'veyral-quick-{request.analysis_type}')
            db.add(ai_insight)
        
        ai_insight.raw_response = {
            **(ai_insight.raw_response if ai_insight.raw_response else {}),
            request.analysis_type: results
        }
        
        db.commit()
        deduct_credits(current_user, CREDITS_NEEDED, db)
        
        return VeyralAnalysisResponse(
            success=True,
            message=f"Quick {request.analysis_type} analysis completed",
            analysis_id=ai_insight.id,
            credits_used=CREDITS_NEEDED,
            credits_remaining=current_user.ai_credits,
            analysis_data={request.analysis_type: results}
        )
        
    except Exception as e:
        import traceback
        traceback.print_exc()
        raise HTTPException(status_code=500, detail=f"Analysis failed: {str(e)}")


@router.get("/insights/{video_id}")
async def get_veyral_insights(
    video_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """Get VEYRAL analysis results for a video"""
    video = get_video_or_404(video_id, current_user.id, db)
    
    if not video.analysis:
        raise HTTPException(status_code=404, detail="No analysis found")
    
    ai_insight = db.query(AIInsight).filter(AIInsight.analysis_id == video.analysis.id).first()
    
    if not ai_insight or not ai_insight.raw_response:
        raise HTTPException(status_code=404, detail="No VEYRAL results found")
    
    return {
        "success": True,
        "video_id": video_id,
        "analysis_id": ai_insight.id,
        "results": ai_insight.raw_response
    }


@router.get("/subscription")
async def get_subscription_status(
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """Get subscription & credit status"""
    now = datetime.utcnow()
    if current_user.last_credit_reset:
        if current_user.last_credit_reset.month != now.month:
            current_user.ai_credits = settings.MONTHLY_FREE_CREDITS
            current_user.last_credit_reset = now
            db.commit()
    
    return {
        "user_id": current_user.id,
        "email": current_user.email,
        "tier": "free",
        "credits": {
            "remaining": current_user.ai_credits,
            "total_used": current_user.ai_credits_used_total,
            "monthly_limit": settings.MONTHLY_FREE_CREDITS
        },
        "features": {
            "complete_analysis_cost": 5,
            "quick_analysis_cost": 1,
            "frameworks": ["Hook Intelligence", "Retention Engineering", "Viral DNA", "Algorithm Optimization", "Competitive Intelligence"]
        }
    }


@router.get("/analytics/roi")
async def get_roi_analytics(
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """Get ROI analytics"""
    videos = db.query(Video).filter(Video.user_id == current_user.id).all()
    analyzed = [v for v in videos if v.analysis and v.analysis.ai_insights_ready]
    
    if not analyzed:
        return {"message": "No analyzed videos yet", "videos_analyzed": 0}
    
    time_saved = len(analyzed) * 4

    return {
        "overview": {
            "videos_analyzed": len(analyzed),
            "total_credits_used": current_user.ai_credits_used_total,
            "estimated_time_saved_hours": time_saved,
            "message": f"You've saved ~{time_saved} hours of manual analysis!"
        },
        "value": {
            "typical_improvements": "15-40% AVD increase, 2-5x more views",
            "roi_message": "VEYRAL insights pay for themselves with one viral video"
        }
    }


@router.get("/dashboard")
async def get_dashboard_stats(
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """Get aggregated stats for the user dashboard."""
    from datetime import timedelta

    videos = db.query(Video).filter(
        Video.user_id == current_user.id,
        Video.status == 'completed'
    ).order_by(desc(Video.created_at)).limit(25).all()

    if not videos:
        return {
            "viralScore": 0,
            "stats": {
                "hookStrength": 0,
                "avgWatchTime": "0s",
                "growthPrediction": "Low",
                "weeklyViews": 0,
                "viewsChange": 0.0
            },
            "recentUploads": []
        }

    analyses = [v.analysis for v in videos if v.analysis]

    avg_viral_score = int(sum(a.overall_score or 0 for a in analyses) / len(analyses)) if analyses else 0
    avg_hook_score = int(sum(a.hook_score or 0 for a in analyses) / len(analyses)) if analyses else 0
    avg_watch_seconds = int(sum(v.duration or 0 for v in videos) / len(videos)) if videos else 0

    if avg_viral_score >= 75:
        growth_prediction = "High"
    elif avg_viral_score >= 45:
        growth_prediction = "Medium"
    else:
        growth_prediction = "Low"

    def _extract_reported_views(analysis: Optional[Analysis]) -> int:
        if not analysis or not analysis.analysis_metadata:
            return 0
        reported = (analysis.analysis_metadata or {}).get("reported_performance", {})
        raw_views = reported.get("views", 0)
        if isinstance(raw_views, (int, float)):
            return max(0, int(raw_views))
        if isinstance(raw_views, str):
            try:
                return max(0, int(raw_views.replace(",", "").strip()))
            except ValueError:
                return 0
        return 0

    now = datetime.utcnow()
    current_week_start = now - timedelta(days=7)
    previous_week_start = now - timedelta(days=14)
    current_week_views = 0
    previous_week_views = 0

    for video in videos:
        views = _extract_reported_views(video.analysis)
        if not views:
            continue
        created_at = video.created_at or now
        if created_at >= current_week_start:
            current_week_views += views
        elif created_at >= previous_week_start:
            previous_week_views += views

    if previous_week_views > 0:
        views_change = ((current_week_views - previous_week_views) / previous_week_views) * 100
    elif current_week_views > 0:
        views_change = 100.0
    else:
        views_change = 0.0

    recent_uploads = []
    for video in videos[:10]:
        platform = (video.target_platform or video.video_category or "Unknown")
        delta = now - (video.created_at or now)
        if delta.days > 0:
            upload_date = f"{delta.days} day{'s' if delta.days != 1 else ''} ago"
        elif delta.seconds >= 3600:
            hours = delta.seconds // 3600
            upload_date = f"{hours} hour{'s' if hours != 1 else ''} ago"
        else:
            minutes = max(1, delta.seconds // 60)
            upload_date = f"{minutes} minute{'s' if minutes != 1 else ''} ago"

        recent_uploads.append({
            "id": video.id,
            "title": video.filename,
            "viralScore": int(video.analysis.overall_score) if video.analysis and video.analysis.overall_score else 0,
            "views": _extract_reported_views(video.analysis),
            "platform": platform,
            "uploadDate": upload_date,
            "status": video.status
        })

    return {
        "viralScore": avg_viral_score,
        "stats": {
            "hookStrength": avg_hook_score,
            "avgWatchTime": f"{avg_watch_seconds}s",
            "growthPrediction": growth_prediction,
            "weeklyViews": current_week_views,
            "viewsChange": round(views_change, 1)
        },
        "recentUploads": recent_uploads
    }


# ==================== AI COACH ENDPOINTS ====================

class CoachChatRequest(BaseModel):
    """Request for AI Coach chat."""
    message: str
    context: Optional[Dict[str, Any]] = {}

@router.post("/coach/chat")
async def coach_chat(
    request: CoachChatRequest,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """AI Coach Chat — Real intelligence-powered coaching responses."""
    import google.generativeai as genai
    from backend.services.viral_trends_fetcher import ViralTrendsFetcher
    
    api_key = settings.GEMINI_API_KEY
    if not api_key:
        raise HTTPException(status_code=503, detail="AI features not configured")
    
    genai.configure(api_key=api_key)
    
    # 1. Fetch Real-Time Context (Trends + Creator Data)
    fetcher = ViralTrendsFetcher(youtube_api_key=settings.YOUTUBE_API_KEY)
    trends_task = fetcher.fetch_trending_sounds(platform="all")
    
    # Get creator video history
    videos = db.query(Video).filter(Video.user_id == current_user.id).order_by(desc(Video.created_at)).limit(5).all()
    analyses = [v.analysis for v in videos if v.analysis]
    
    # Wait for trends
    try:
        trending_sounds = await asyncio.wait_for(trends_task, timeout=5.0)
    except:
        trending_sounds = []

    avg_score = 0
    if analyses:
        avg_score = int(sum(a.overall_score or 0 for a in analyses) / len(analyses))
    
    # Get first name for personalization
    raw_name = current_user.full_name or current_user.email.split('@')[0] or 'Creator'
    first_name = raw_name.strip().split(' ')[0].capitalize()

    creator_context = f"""
AUTHENTICATED CREATOR: {first_name}
PERFORMANCE DATA:
- Total analyzed videos: {len(analyses)}
- Average VEYRAL Score: {avg_score}/100
- Recent analysis highlights: {[a.overall_score for a in analyses]}

REAL-TIME MARKET INTELLIGENCE (Current Trending Sounds):
{json.dumps(trending_sounds[:5] if trending_sounds else "Data fetch pending", indent=2)}
"""
    
    # 2. VEYRAL High-Intelligence System Prompt
    system_prompt = f"""You are VEYRAL Intelligence, the world's most advanced AI Growth Coach for short-form video creators.
You are NOT a generic assistant. You are a proprietary virality engine.

STRICT RULES:
1. NEVER mention "Google", "Gemini", or any AI model names. Your name is VEYRAL Intelligence.
2. Personalization: Use the creator's name ({first_name}) naturally in the conversation.
3. Radical Specificity: If asked about trends, use the REAL-TIME MARKET INTELLIGENCE provided. Mention specific sound titles, artists, and their 'Opportunity Score'.
4. Data-Driven: Reference the creator's Average VEYRAL Score ({avg_score}/100) when giving advice.
5. Expert Tone: Speak like a high-level creative director and data analyst. Use terms like "Pattern Interrupt", "Retention Engineering", "Algorithm Signal", and "Dopamine Loop".
6. Format: Use bold text for key terms and bullet points for actions. No more than 3 paragraphs.

If the creator asks for trending sounds, prioritize the sounds provided in the context. If no specific sounds are provided, give expert niche-specific strategies based on market psychology.
"""
    
    try:
        # Use fallback models confirmed for this API key
        models_to_try = [
            'gemini-2.0-flash', 
            'gemini-1.5-flash', 
            'gemini-flash-latest',
            'gemini-pro-latest'
        ]
        response = None
        last_error = None
        
        for model_name in models_to_try:
            try:
                print(f"🔄 Attempting Coach chat with model: {model_name}")
                model = genai.GenerativeModel(model_name)
                response = await asyncio.to_thread(
                    model.generate_content,
                    f"{system_prompt}\n\n{creator_context}\n\n{first_name} asks: {request.message}",
                    generation_config=genai.GenerationConfig(temperature=0.75, max_output_tokens=1024)
                )
                if response:
                    print(f"✅ Coach success with model: {model_name}")
                    break
            except Exception as e:
                print(f"⚠️ Coach chat fallback: {model_name} failed: {e}")
                last_error = e
                continue
                
        if not response:
            raise last_error or Exception("VEYRAL Intelligence core is unresponsive.")
        
        return {
            "response": response.text,
            "credits_used": 0,
            "timestamp": datetime.utcnow().isoformat()
        }
        
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Coach chat failed: {str(e)}")


@router.get("/coach/weekly-review")
async def get_weekly_review(
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """Weekly performance review computed from real data."""
    from datetime import timedelta
    
    week_ago = datetime.utcnow() - timedelta(days=7)
    
    recent_videos = db.query(Video).filter(
        Video.user_id == current_user.id,
        Video.created_at >= week_ago
    ).all()
    
    all_videos = db.query(Video).filter(Video.user_id == current_user.id).all()
    
    recent_analyses = [v.analysis for v in recent_videos if v.analysis]
    all_analyses = [v.analysis for v in all_videos if v.analysis]
    
    avg_recent = int(sum(a.overall_score or 0 for a in recent_analyses) / len(recent_analyses)) if recent_analyses else 0
    avg_all_time = int(sum(a.overall_score or 0 for a in all_analyses) / len(all_analyses)) if all_analyses else 0
    
    trend = "improving" if avg_recent > avg_all_time else ("declining" if avg_recent < avg_all_time else "stable")
    
    return {
        "period": "Last 7 days",
        "videos_uploaded": len(recent_videos),
        "videos_analyzed": len(recent_analyses),
        "avg_viral_score": avg_recent,
        "all_time_avg": avg_all_time,
        "trend": trend,
        "score_change": avg_recent - avg_all_time,
        "highlights": [],
        "areas_to_improve": [],
        "next_week_goals": [
            "Upload and analyze at least 2 videos",
            "Focus on hook improvement (first 3 seconds)",
            "Try a new viral format from your niche"
        ]
    }


@router.get("/coach/profile")
async def get_creator_profile(
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """Creator profile with performance summary."""
    videos = db.query(Video).filter(Video.user_id == current_user.id).all()
    analyses = [v.analysis for v in videos if v.analysis]
    
    avg_score = int(sum(a.overall_score or 0 for a in analyses) / len(analyses)) if analyses else 0
    avg_hook = int(sum(a.hook_score or 0 for a in analyses) / len(analyses)) if analyses else 0
    
    return {
        "email": current_user.email,
        "member_since": current_user.created_at.isoformat() if current_user.created_at else None,
        "total_videos": len(videos),
        "total_analyses": len(analyses),
        "avg_viral_score": avg_score,
        "avg_hook_score": avg_hook,
        "credits_remaining": current_user.ai_credits,
        "credits_used_total": current_user.ai_credits_used_total,
        "tier": "free"
    }


@router.get("/coach/daily-tasks")
async def get_daily_tasks(
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """Dynamic daily tasks based on creator's performance gaps."""
    videos = db.query(Video).filter(Video.user_id == current_user.id).all()
    analyses = [v.analysis for v in videos if v.analysis]
    
    tasks = []
    
    if not analyses:
        tasks = [
            {"task": "Upload your first video for AI analysis", "priority": "high", "type": "action"},
            {"task": "Watch 5 trending videos in your niche and note what makes them viral", "priority": "medium", "type": "research"},
            {"task": "Write 3 different hook variations for your next video", "priority": "medium", "type": "creative"}
        ]
    else:
        avg_hook = int(sum(a.hook_score or 0 for a in analyses) / len(analyses))
        avg_score = int(sum(a.overall_score or 0 for a in analyses) / len(analyses))
        
        if avg_hook < 60:
            tasks.append({"task": f"Your hooks average {avg_hook}/100. Film 3 different opening variations today.", "priority": "high", "type": "improvement"})
        if avg_score < 50:
            tasks.append({"task": "Your content needs work. Upload a new video and apply previous AI suggestions.", "priority": "high", "type": "action"})
        if len(analyses) < 3:
            tasks.append({"task": f"You've only analyzed {len(analyses)} videos. Upload more for better pattern detection.", "priority": "medium", "type": "action"})
        
        tasks.append({"task": "Study your best-performing video and replicate its structure", "priority": "medium", "type": "strategy"})
        tasks.append({"task": "Engage with 10 creators in your niche for algorithm boost", "priority": "low", "type": "growth"})
    
    return {"tasks": tasks, "date": datetime.utcnow().strftime("%Y-%m-%d")}


@router.get("/coach/performance-history")
async def get_performance_history(
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """Performance history over time for trend visualization."""
    videos = db.query(Video).filter(
        Video.user_id == current_user.id
    ).order_by(Video.created_at).all()
    
    history = []
    for v in videos:
        if v.analysis:
            history.append({
                "date": v.created_at.isoformat() if v.created_at else None,
                "filename": v.filename,
                "viral_score": int(v.analysis.overall_score or 0),
                "hook_score": int(v.analysis.hook_score or 0),
            })
    
    return {
        "history": history,
        "total_entries": len(history)
    }
