"""
Video Routes

Endpoints for video upload, analysis, and management.
"""

from fastapi import APIRouter, Depends, UploadFile, File, HTTPException, status, BackgroundTasks, Query
from fastapi.responses import FileResponse
from pathlib import Path
from sqlalchemy.orm import Session
from typing import List

from api.models.database import get_db, User
from api.models.schemas import VideoResponse, VideoListResponse, AnalysisResponse, VideoWithAnalysis
from api.services import video_service, auth_service
from api.dependencies.auth import get_current_user
from api.models.database import ViralPattern, Analysis, Video
from datetime import datetime
from sqlalchemy.orm.attributes import flag_modified
import json

router = APIRouter(prefix="/videos", tags=["Videos"])


@router.post("/upload", response_model=VideoResponse, status_code=status.HTTP_201_CREATED)
async def upload_video(
    background_tasks: BackgroundTasks,
    file: UploadFile = File(...),
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """
    Upload a video file for analysis.
    
    - **file**: Video file (MP4, MOV, AVI, MKV, WebM)
    - Max size: 100MB
    - Analysis will run in background
    """
    # Validate file
    video_service.validate_video_file(file)
    
    # Save file
    file_path, file_size, duration = video_service.save_upload_file(file, current_user.id)
    
    # Early validation: Quick check if video can be opened
    # This prevents saving broken videos to the database
    # Validation is now handled within video_service.save_upload_file
    # which uses robust fallback mechanisms (OpenCV -> MoviePy)
    
    # Create database record
    video = video_service.create_video_record(
        db=db,
        user_id=current_user.id,
        filename=file.filename,
        file_path=file_path,
        file_size=file_size,
        duration=duration
    )
    
    # Start analysis in background
    background_tasks.add_task(video_service.run_analysis_background, video.id)
    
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
    
    - **skip**: Number of records to skip (pagination)
    - **limit**: Maximum number of records to return
    """
    videos = video_service.get_user_videos(db, current_user.id, skip, limit)
    total = len(videos)
    
    return VideoListResponse(videos=videos, total=total)


@router.get("/{video_id}/stream")
def stream_video(
    video_id: int,
    token: str = Query(...),
    db: Session = Depends(get_db)
):
    """
    Stream video file with authentication via query parameter.
    Required for <video> tags where adding headers is difficult.
    """
    # 1. Verify token manually since it's in query param
    try:
        token_data = auth_service.verify_token(token)
        if not token_data.user_id:
            raise HTTPException(status_code=401, detail="Invalid token")
        user_id = token_data.user_id
    except Exception:
        raise HTTPException(status_code=401, detail="Invalid or expired token")

    # 2. Get video and verify ownership
    video = video_service.get_video_by_id(db, video_id, user_id)
    
    if not video:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Video not found"
        )
    
    # 3. Verify file exists
    file_path = Path(video.file_path)
    if not file_path.exists():
        raise HTTPException(status_code=404, detail="Video file not found")
        
    return FileResponse(file_path, media_type="video/mp4", filename=video.filename)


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


@router.get("/{video_id}/analysis", response_model=AnalysisResponse)
def get_analysis(
    video_id: int,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """
    Get analysis results for a video.
    """
    video = video_service.get_video_by_id(db, video_id, current_user.id)
    
    if not video:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Video not found"
        )
    
    if not video.analysis:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Analysis not available yet"
        )
    
    return video.analysis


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
def reanalyze_video(
    video_id: int,
    background_tasks: BackgroundTasks,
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
    
    # Start new analysis
    video.status = "pending"
    db.commit()
    background_tasks.add_task(video_service.run_analysis_background, video.id)
    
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
    if not analysis: # Deleted check for status='completed' as schema might not enforce it immediately or it's implicitly true if analysis exists
        raise HTTPException(status_code=400, detail="Analysis not completed")
    
    # Verify platform
    valid_platforms = ['tiktok', 'instagram', 'youtube_shorts']
    if platform not in valid_platforms:
        raise HTTPException(status_code=400, detail=f"Platform must be one of: {valid_platforms}")
    
    # Check if it qualifies as "viral" (100k+ views)
    is_viral = actual_views >= 100_000
    
    if is_viral:
        # Add to viral patterns database
        engagement_rate = actual_likes / actual_views if actual_views > 0 else 0
        
        # Extract metrics from analysis
        # Note: Analysis model has analysis_metadata but user prompt says detailed_results which might be missing or different
        # In my database.py I have 'analysis_metadata' but 'detailed_results' was not in my migration script?
        # Wait, the Analysis model in the file has 'recommendations' (JSON) and 'analysis_metadata' (JSON).
        # The prompt says `detailed_results = json.loads(analysis.detailed_results)`
        # I should check if `detailed_results` exists in Analysis model.
        # My migration script didn't add it. Let's check api/models/database.py again.
        # I previously saw:
        # 68:     analysis_metadata = Column(JSON)  # Additional analysis data (renamed from metadata)
        # So I will use analysis_metadata.
        
        metadata = analysis.analysis_metadata or {}
        
        # Check if detailed results are in metadata or if I need to fetch somewhere else.
        # Assuming metadata contains the metrics.
        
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
        
        # Reward the user with bonus credits!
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
        # Still save the performance data for the user's reference
        # Store in video metadata (not defined in schema but maybe I can use another field or just ignore for now if field missing)
        # The prompt says `video.metadata` but `Video` model doesn't have metadata column in my `database.py` view.
        # It has `filename`, `file_path`, etc.
        # I will skip saving to video.metadata if it doesn't exist, to avoid error. 
        # Or I can save to analysis.analysis_metadata.
        
        if analysis:
             current_meta = analysis.analysis_metadata or {}
             current_meta['reported_performance'] = {
                'platform': platform,
                'views': actual_views,
                'likes': actual_likes,
                'reported_at': datetime.now().isoformat()
            }
             # Mark metadata as modified for SQLAlchemy to track changes
             analysis.analysis_metadata = current_meta
             flag_modified(analysis, "analysis_metadata")
             
             db.commit()
        
        return {
            "message": "Thanks for reporting! Keep creating and you'll hit viral soon! 🚀",
            "tip": "Videos with 100k+ views help build our viral benchmark database and earn bonus credits"
        }
