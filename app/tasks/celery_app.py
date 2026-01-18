"""Celery application configuration."""
from celery import Celery
from celery.schedules import crontab
import logging

from app.config import get_settings

logger = logging.getLogger(__name__)

settings = get_settings()

# Create Celery application
celery_app = Celery(
    "crypto_price_tracker",
    broker=settings.redis_url,
    backend=settings.redis_url,
    include=["app.tasks.price_tasks"],
)

# Configure Celery
celery_app.conf.update(
    task_serializer="json",
    accept_content=["json"],
    result_serializer="json",
    timezone="UTC",
    enable_utc=True,
    task_track_started=True,
    task_time_limit=300,  # 5 minutes
    task_soft_time_limit=240,  # 4 minutes
    worker_prefetch_multiplier=1,
    worker_max_tasks_per_child=1000,
)

# Configure periodic tasks
celery_app.conf.beat_schedule = {
    "fetch-crypto-prices-every-minute": {
        "task": "app.tasks.price_tasks.fetch_and_save_prices",
        "schedule": crontab(minute="*"),  # Every minute
    },
}

logger.info("Celery application configured")