from celery import Celery
from app.config import settings

# Initialize Celery app
# The name 'app.worker' matches the file location for 'celery -A app.worker'
celery_app = Celery(
    "youtube_analyzer",
    broker=str(settings.REDIS_URL),
    backend=str(settings.REDIS_URL),
    include=['app.tasks.sample']
)

# Optional: Load task modules from all registered apps or specific paths
# celery_app.autodiscover_tasks(['app.tasks'])

celery_app.conf.update(
    task_serializer="json",
    accept_content=["json"],
    result_serializer="json",
    timezone="UTC",
    enable_utc=True,
    broker_connection_retry_on_startup=True,
)
