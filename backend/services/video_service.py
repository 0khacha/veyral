"""
video_service.py
Video Service

Business logic for video upload, storage, and analysis.
"""

import os
import shutil
import logging
import re
from pathlib import Path
from typing import List, Optional
from datetime import datetime
from sqlalchemy.orm import Session
from fastapi import UploadFile, HTTPException, status

from backend.models.database import Video, Analysis, User, SessionLocal
from backend.config import settings
import sys
# sys.path.append(str(Path(__file__).parent.parent.parent)) # Removed hacking

# Configure logging
logger = logging.getLogger(__name__)

# Import existing analysis modules
from backend.core.video_processor import VideoProcessor
from backend.core.hook_analyzer import HookAnalyzer
from backend.core.pacing_analyzer import PacingAnalyzer
from backend.core.caption_analyzer import CaptionAnalyzer
from backend.core.recommender import RecommendationEngine
from backend.core.utils import convert_numpy_types, get_video_duration_fallback
from backend.services.premium_video_analyzer import premium_analyzer
import asyncio


def validate_video_file(file: UploadFile) -> None:
    """Validate uploaded video file."""
    # Check file extension
    file_ext = Path(file.filename).suffix.lower()
    if file_ext not in settings.ALLOWED_VIDEO_FORMATS:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=f"Invalid file format. Allowed: {', '.join(settings.ALLOWED_VIDEO_FORMATS)}"
        )
    
    # Check file size (if available)
    if hasattr(file, 'size') and file.size:
        if file.size > settings.MAX_UPLOAD_SIZE:
            raise HTTPException(
                status_code=status.HTTP_413_REQUEST_ENTITY_TOO_LARGE,
                detail=f"File too large. Max size: {settings.MAX_UPLOAD_SIZE / 1024 / 1024}MB"
            )


def save_upload_file(file: UploadFile, user_id: int) -> tuple[str, int, float]:
    """
    Save uploaded file to disk.
    
    Returns:
        tuple: (file_path, file_size, duration)
    """
    # Create user-specific directory
    user_dir = settings.UPLOAD_DIR / str(user_id)
    user_dir.mkdir(parents=True, exist_ok=True)
    
    # Generate unique filename
    # Generate unique filename with sanitization
    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    file_ext = Path(file.filename).suffix
    
    # Sanitize filename: remove special chars, spaces, and path components
    # Allow only alphanumeric, underscores, hyphens
    clean_name = re.sub(r'[^a-zA-Z0-9_\-]', '', Path(file.filename).stem)
    # Ensure it's not empty/dots only
    if not clean_name or clean_name.replace('.', '') == '':
        clean_name = "unnamed_video"
        
    safe_filename = f"{timestamp}_{clean_name}{file_ext}"
    file_path = user_dir / safe_filename
    
    # Save file
    try:
        with open(file_path, "wb") as buffer:
            shutil.copyfileobj(file.file, buffer)
        
        file_size = file_path.stat().st_size
        
        # improved validation
        try:
             duration, method = get_video_duration_fallback(str(file_path))
             if duration <= 0:
                 raise ValueError("Invalid video duration (0s)")
             
             # PREMIUM LIMIT: Enforce 6-minute maximum for quality analysis
             if duration > settings.MAX_VIDEO_DURATION:
                 raise ValueError(
                     f"Video too long ({duration:.1f}s). Maximum duration is {settings.MAX_VIDEO_DURATION}s (6 minutes) "
                     f"to ensure premium analysis quality and prevent timeouts."
                 )
             
             logger.info(f"Video validated via {method}: {duration:.2f}s")
        except Exception as e:
             # Validation failed, clean up
             if file_path.exists():
                 file_path.unlink()
             logger.error(f"Video validation failed: {e}")
             raise HTTPException(
                 status_code=status.HTTP_422_UNPROCESSABLE_ENTITY,
                 detail=f"Invalid video file: {str(e)}"
             )

        return str(file_path), file_size, duration
    
    except HTTPException:
        raise
    except Exception as e:
        # Clean up on unexpected error
        if file_path.exists():
            file_path.unlink()
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Failed to save file: {str(e)}"
        )


def create_video_record(
    db: Session,
    user_id: int,
    filename: str,
    file_path: str,
    file_size: int,
    duration: Optional[float] = None
) -> Video:
    """Create video database record."""
    video = Video(
        user_id=user_id,
        filename=filename,
        file_path=file_path,
        file_size=file_size,
        duration=duration,
        status="pending"
    )
    
    db.add(video)
    db.commit()
    db.refresh(video)
    
    return video


def analyze_video(db: Session, video_id: int) -> Analysis:
    """
    Analyze video using Premium Intelligence Engine.
    """
    # Get video record with user relationship eagerly loaded if possible, 
    # but lazy loading works too since we're in a session.
    video = db.query(Video).filter(Video.id == video_id).first()
    if not video:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Video not found"
        )
    
    try:
        # Run premium analysis
        # This function is called from BackgroundTasks which runs in a thread pool,
        # so we need to create a new event loop for async operations
        try:
             # Try to get existing event loop (shouldn't exist in thread pool)
             loop = asyncio.get_running_loop()
             # If we got here, we're in an async context - use run_until_complete
             logger.warning("Detected existing event loop in background task")
             return loop.run_until_complete(premium_analyzer.analyze_video_complete(db, video, video.user)) 
        except RuntimeError:
             # No event loop exists (normal case) - create one with asyncio.run()
             logger.info("Creating new event loop for premium analysis")
             return asyncio.run(premium_analyzer.analyze_video_complete(db, video, video.user))

    except HTTPException:
        raise
    
    except Exception as e:
        # Fallback to updating status if premium analysis crashed without updating it
        logger.error(f"Premium analysis wrapper failed: {e}", exc_info=True)
        # Note: Database persistence of error state is handled inside analyze_video_complete
        # If it failed before that, we do it here:
        if video.status != "failed":
            video.status = "failed"
            video.error_message = f"System error: {str(e)}"
            db.commit()
            
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Analysis failed: {str(e)}"
        )


def get_user_videos(db: Session, user_id: int, skip: int = 0, limit: int = 100) -> List[Video]:
    """Get a slice of videos for a user (paginated)."""
    return db.query(Video).filter(Video.user_id == user_id).order_by(Video.created_at.desc()).offset(skip).limit(limit).all()


def get_user_videos_count(db: Session, user_id: int) -> int:
    """Get the total count of videos for a user."""
    return db.query(Video).filter(Video.user_id == user_id).count()


def get_video_by_id(db: Session, video_id: int, user_id: int) -> Optional[Video]:
    """Get video by ID (with user ownership check)."""
    return db.query(Video).filter(
        Video.id == video_id,
        Video.user_id == user_id
    ).first()


def delete_video(db: Session, video_id: int, user_id: int) -> bool:
    """Delete video and associated files."""
    video = get_video_by_id(db, video_id, user_id)
    
    if not video:
        return False
    
    # Delete file from disk
    try:
        file_path = Path(video.file_path)
        if file_path.exists():
            file_path.unlink()
    except Exception as e:
        print(f"Warning: Failed to delete file {video.file_path}: {e}")
    
    # Delete database record (cascade will delete analysis)
    db.delete(video)
    db.commit()
    
    return True


def run_analysis_background(video_id: int):
    """
    Run video analysis in a background task with a fresh DB session.
    """
    db = SessionLocal()
    try:
        analyze_video(db, video_id)
    except Exception as e:
        print(f"Background analysis failed for video {video_id}: {e}")
        # Rollback the failed transaction
        db.rollback()
        
        # Analysis function handles status updates, but just in case
        try:
            video = db.query(Video).filter(Video.id == video_id).first()
            if video:
                video.status = "failed"
                video.error_message = str(e)
                db.commit()
        except Exception as db_e:
            print(f"Failed to update error status: {db_e}")
    finally:
        db.close()
