from celery import Celery
import os
from backend.config import settings

# Initialize Celery
celery_app = Celery(
    "viral_optimizer",
    broker=os.getenv("CELERY_BROKER_URL", "redis://redis:6379/0"),
    backend=os.getenv("CELERY_RESULT_BACKEND", "redis://redis:6379/0")
)

# Optional configuration
celery_app.conf.update(
    task_serializer="json",
    accept_content=["json"],
    result_serializer="json",
    timezone="UTC",
    enable_utc=True,
    task_track_started=True,
    task_time_limit=3600,  # 1 hour max per task
)

# Auto-discover tasks in services
celery_app.autodiscover_tasks(['backend.services'])

# Beat schedule for periodic tasks
celery_app.conf.beat_schedule = {
    'fetch-trends-every-6-hours': {
        'task': 'fetch_all_trends_task',
        'schedule': 21600.0,  # 6 hours in seconds
    },
}
