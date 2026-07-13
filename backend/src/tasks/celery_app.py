from celery import Celery
from src.core.config import settings

celery_app = Celery(
    "file_tasks",
    broker=settings.redis_url,
    backend=settings.redis_url,
    include=[
        "src.tasks.file_processing"
    ]
)
