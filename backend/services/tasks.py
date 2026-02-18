import logging
from backend.celery_app import celery_app
from backend.models.database import SessionLocal, Video
from backend.services.video_service import analyze_video

logger = logging.getLogger(__name__)

@celery_app.task(name="analyze_video_task", bind=True, max_retries=3)
def analyze_video_task(self, video_id: int):
    """
    Celery task to run video analysis.
    """
    logger.info(f"🚀 Starting background analysis for video {video_id}")
    db = SessionLocal()
    try:
        # Update status to processing
        video = db.query(Video).filter(Video.id == video_id).first()
        if video:
            video.status = "processing"
            db.commit()
        
        # Run the analysis
        analyze_video(db, video_id)
        logger.info(f"✅ Analysis completed for video {video_id}")
        
    except Exception as e:
        logger.error(f"❌ Background analysis failed for video {video_id}: {e}")
        db.rollback()
        
        # Handle retry logic
        try:
            self.retry(exc=e, countdown=60) # Retry after 1 minute
        except Exception:
            # If we're out of retries, mark as failed
            video = db.query(Video).filter(Video.id == video_id).first()
            if video:
                video.status = "failed"
                video.error_message = str(e)
                db.commit()
    finally:
        db.close()
