"""
Video Routes

Endpoints for video upload, analysis, and management.
CRITICAL FIX: Analysis now works WITHOUT Celery/Redis by falling back to BackgroundTasks.
"""

from fastapi import APIRouter, Depends, UploadFile, File, HTTPException, status, BackgroundTasks, Query
from fastapi.responses import FileResponse
from pathlib import Path
from sqlalchemy.orm import Session
from typing import List, Dict, Any

from backend.models.database import get_db, User
from backend.models.schemas import VideoResponse, VideoListResponse, AnalysisResponse, VideoWithAnalysis
from backend.services import video_service, auth_service
from backend.dependencies.auth import get_current_user
from backend.models.database import ViralPattern, Analysis, Video
from datetime import datetime
from sqlalchemy.orm.attributes import flag_modified
import json
import logging

logger = logging.getLogger(__name__)

router = APIRouter(prefix="/videos", tags=["Videos"])


def _try_celery_or_fallback(video_id: int, background_tasks: BackgroundTasks):
    """
    Try to dispatch analysis via Celery. If Redis/Celery is unavailable,
    fall back to FastAPI BackgroundTasks (runs in-process).
    """
    try:
        from backend.services.tasks import analyze_video_task
        # Test if broker is reachable by sending the task
        result = analyze_video_task.delay(video_id)
        logger.info(f"✅ Celery task dispatched: {result.id} for video {video_id}")
    except Exception as e:
        # Celery/Redis not available — use in-process background task
        logger.warning(f"⚠️ Celery unavailable ({type(e).__name__}: {e}). Using BackgroundTasks fallback.")
        background_tasks.add_task(video_service.run_analysis_background, video_id)


@router.post("/upload", response_model=VideoResponse, status_code=status.HTTP_201_CREATED)
async def upload_video(
    file: UploadFile = File(...),
    background_tasks: BackgroundTasks = BackgroundTasks(),
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """
    Upload a video file for analysis.
    
    - **file**: Video file (MP4, MOV, AVI, MKV, WebM)
    - Max size: 100MB
    - Analysis runs automatically (Celery if available, otherwise in-process)
    """
    # Validate file
    video_service.validate_video_file(file)
    
    # Save file
    file_path, file_size, duration = video_service.save_upload_file(file, current_user.id)
    
    # Create database record
    video = video_service.create_video_record(
        db=db,
        user_id=current_user.id,
        filename=file.filename,
        file_path=file_path,
        file_size=file_size,
        duration=duration
    )
    
    # Start analysis — smart dispatch with fallback
    _try_celery_or_fallback(video.id, background_tasks)
    
    return video


@router.get("", response_model=VideoListResponse)
def list_videos(
    skip: int = 0,
    limit: int = 100,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """
    Get list of user's uploaded videos.
    """
    # Fetch paginated videos
    videos = video_service.get_user_videos(db, current_user.id, skip, limit)
    
    # Get total count for pagination metadata
    total = video_service.get_user_videos_count(db, current_user.id)
    
    # Calculate pagination info
    page = (skip // limit) + 1 if limit > 0 else 1
    
    return VideoListResponse(
        videos=videos, 
        total=total,
        page=page,
        page_size=limit
    )


@router.get("/{video_id}/stream")
def stream_video(
    video_id: int,
    token: str = Query(...),
    db: Session = Depends(get_db)
):
    """
    Stream video file with authentication via query parameter.
    """
    try:
        token_data = auth_service.verify_token(token)
        if not token_data.user_id:
            raise HTTPException(status_code=401, detail="Invalid token")
        user_id = token_data.user_id
    except Exception:
        raise HTTPException(status_code=401, detail="Invalid or expired token")

    video = video_service.get_video_by_id(db, video_id, user_id)
    
    if not video:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Video not found"
        )
    
    file_path = Path(video.file_path)
    if not file_path.exists():
        raise HTTPException(status_code=404, detail="Video file not found")
        
    return FileResponse(file_path, media_type="video/mp4", filename=video.filename)


@router.get("/{video_id}/status")
def get_video_status(
    video_id: int,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """
    Get video analysis status. Lightweight endpoint for polling.
    Returns the current state in the job state machine:
    pending → processing → completed → failed
    """
    video = video_service.get_video_by_id(db, video_id, current_user.id)
    
    if not video:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Video not found"
        )
    
    response = {
        "video_id": video.id,
        "status": video.status,
        "filename": video.filename,
    }
    
    if video.status == "failed":
        response["error_message"] = video.error_message
    
    if video.status == "completed" and video.analysis:
        response["analysis_id"] = video.analysis.id
        response["overall_score"] = video.analysis.overall_score
        response["ai_insights_ready"] = video.analysis.ai_insights_ready
    
    return response


@router.get("/{video_id}", response_model=VideoWithAnalysis)
def get_video(
    video_id: int,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """
    Get video details including analysis results.
    """
    video = video_service.get_video_by_id(db, video_id, current_user.id)
    
    if not video:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Video not found"
        )
    
    return video


@router.get("/{video_id}/analysis", response_model=Dict[str, Any])
def get_analysis(
    video_id: int,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """
    Get analysis results for a video.
    Returns status info if analysis is still in progress.
    
    State machine:
    - pending: Video uploaded, analysis queued
    - processing: Analysis actively running
    - completed: Analysis finished with results
    - failed: Analysis failed with error
    """
    from backend.models.database import AIInsight
    
    video = video_service.get_video_by_id(db, video_id, current_user.id)
    
    if not video:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Video not found"
        )
    
    # If analysis exists, return it
    if video.analysis:
        analysis_data = AnalysisResponse.model_validate(video.analysis).model_dump()
        analysis_data['status'] = video.status
        
        # Ensure ai_insights_ready is in the response
        if video.analysis.ai_insights_ready:
            analysis_data['ai_insights_ready'] = True
        
        # Include AI insights if available
        ai_insight = db.query(AIInsight).filter_by(analysis_id=video.analysis.id).first()
        if ai_insight:
            if ai_insight.raw_response and ai_insight.raw_response.get('error'):
                analysis_data['ai_insights'] = {
                    'status': 'error',
                    'error_message': ai_insight.raw_response.get('error', 'Unknown error'),
                }
            else:
                analysis_data['ai_insights'] = {
                    'status': 'ready',
                    'semantic_analysis': ai_insight.semantic_analysis,
                    'hook_evaluation': ai_insight.hook_evaluation,
                    'recommendations': ai_insight.recommendations,
                    'content_quality_score': ai_insight.content_quality_score,
                    'trend_alignment': ai_insight.trend_alignment,
                    'raw_response': ai_insight.raw_response,
                }
        elif video.analysis.ai_insights_requested:
            if video.status == 'analyzing_ai':
                analysis_data['ai_insights'] = {
                    'status': 'processing',
                    'message': 'AI analysis in progress...'
                }
            else:
                analysis_data['ai_insights'] = {
                    'status': 'available',
                    'credits_remaining': current_user.ai_credits,
                    'error': 'Previous analysis interrupted. Please try again.'
                }
        else:
            analysis_data['ai_insights'] = {
                'status': 'available',
                'credits_remaining': current_user.ai_credits
            }
        
        return analysis_data
    
    # Otherwise return status information
    return {
        "id": None,
        "video_id": video.id,
        "status": video.status,
        "error_message": video.error_message,
        "ai_insights_ready": False,
        "message": _get_status_message(video.status)
    }


def _get_status_message(status: str) -> str:
    """Return human-readable status message."""
    messages = {
        "pending": "Your video is queued for analysis. This usually takes 30-60 seconds.",
        "processing": "AI is analyzing your video right now. Almost done...",
        "completed": "Analysis complete!",
        "failed": "Analysis failed. Please try uploading again.",
        "analyzing_ai": "Running deep AI analysis on your video..."
    }
    return messages.get(status, "Unknown status")


@router.delete("/{video_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_video(
    video_id: int,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """
    Delete a video and its analysis results.
    """
    success = video_service.delete_video(db, video_id, current_user.id)
    
    if not success:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Video not found"
        )
    
    return None


@router.post("/{video_id}/reanalyze", response_model=VideoResponse)
async def reanalyze_video(
    video_id: int,
    background_tasks: BackgroundTasks = BackgroundTasks(),
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """
    Re-run analysis on an existing video.
    """
    video = video_service.get_video_by_id(db, video_id, current_user.id)
    
    if not video:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Video not found"
        )
    
    # Delete existing analysis
    if video.analysis:
        db.delete(video.analysis)
        db.commit()
    
    video.status = "pending"
    db.commit()
    
    _try_celery_or_fallback(video.id, background_tasks)
    
    return video


@router.post("/{video_id}/report-performance")
async def report_viral_performance(
    video_id: int,
    actual_views: int,
    actual_likes: int,
    platform: str,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """
    Users report how their video performed after posting.
    If it went viral, we add it to our benchmark database!
    """
    
    video = db.query(Video).filter_by(id=video_id, user_id=current_user.id).first()
    if not video:
        raise HTTPException(status_code=404, detail="Video not found")
    
    analysis = video.analysis
    if not analysis:
        raise HTTPException(status_code=400, detail="Analysis not completed")
    
    # Verify platform
    valid_platforms = ['tiktok', 'instagram', 'youtube_shorts']
    if platform not in valid_platforms:
        raise HTTPException(status_code=400, detail=f"Platform must be one of: {valid_platforms}")
    
    # Check if it qualifies as "viral" (100k+ views)
    is_viral = actual_views >= 100_000
    
    if is_viral:
        engagement_rate = actual_likes / actual_views if actual_views > 0 else 0
        metadata = analysis.analysis_metadata or {}
        
        viral_pattern = ViralPattern(
            platform=platform,
            video_id=f"user_{video.id}_{int(datetime.now().timestamp())}",
            category=metadata.get('category', 'general'),
            views=actual_views,
            likes=actual_likes,
            engagement_rate=engagement_rate,
            duration=metadata.get('duration', video.duration or 0),
            hook_type=metadata.get('hook_type', 'unknown'),
            avg_cuts_per_sec=metadata.get('cuts_per_second', 0),
            has_face_in_hook=metadata.get('has_face', False),
            has_text_overlay=metadata.get('has_text', False),
            manually_curated=False,
            user_contributed=True,
            notes=f"User {current_user.email} reported viral success"
        )
        
        db.add(viral_pattern)
        
        bonus_credits = 3
        current_user.ai_credits += bonus_credits
        
        db.commit()
        
        return {
            "message": "🎉 Amazing! Your viral video is now helping other creators!",
            "reward": f"+{bonus_credits} AI analysis credits",
            "new_credit_balance": current_user.ai_credits,
            "contribution_id": viral_pattern.id
        }
    
    else:
        if analysis:
             current_meta = analysis.analysis_metadata or {}
             current_meta['reported_performance'] = {
                'platform': platform,
                'views': actual_views,
                'likes': actual_likes,
                'reported_at': datetime.now().isoformat()
            }
             analysis.analysis_metadata = current_meta
             flag_modified(analysis, "analysis_metadata")
             
             db.commit()
        
        return {
            "message": "Thanks for reporting! Keep creating and you'll hit viral soon!",
            "tip": "Videos with 100k+ views help build our viral benchmark database and earn bonus credits"
        }
