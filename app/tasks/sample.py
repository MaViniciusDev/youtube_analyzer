import logging
from celery import shared_task

logger = logging.getLogger(__name__)

@shared_task(name="test_celery_plumbing")
def test_celery_plumbing(message: str = "Hello from Celery!"):
    """
    A simple task to verify that the Celery worker is running and processing tasks.
    """
    logger.info(f"Task received: {message}")
    return {"status": "success", "message": message}
