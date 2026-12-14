# nike_webstore_api/celery.py
import os
from celery import Celery
from celery.schedules import crontab
from django.conf import settings
import logging

logger = logging.getLogger(__name__)

# set the default Django settings module for the 'celery' program.
os.environ.setdefault("DJANGO_SETTINGS_MODULE", "nike_webstore_api.settings")

app = Celery("nike_webstore_api")

# Load configuration from Django settings, CELERY_ prefixed keys will be read.
app.config_from_object("django.conf:settings", namespace="CELERY")

# Auto-discover task modules in installed apps (apps/*/tasks.py)
app.autodiscover_tasks()

# Optional: a default beat schedule (override in production)
app.conf.beat_schedule = getattr(settings, "CELERY_BEAT_SCHEDULE", {
    # Example: daily job at 2:00 to run loyalty expiry or reports
    "daily-loyalty-summary": {
        "task": "orders.tasks.daily_loyalty_summary",
        "schedule": crontab(hour=2, minute=0),
        "args": (),
    },
})

# Recommended task serializer settings
app.conf.update(
    task_serializer="json",
    accept_content=["json"],
    result_serializer="json",
    timezone=getattr(settings, "CELERY_TIMEZONE", "UTC"),
    task_track_started=getattr(settings, "CELERY_TASK_TRACK_STARTED", True),
    task_time_limit=getattr(settings, "CELERY_TASK_TIME_LIMIT", 60 * 30),
)

logger.info("Celery app configured (broker=%s)", getattr(settings, "CELERY_BROKER_URL", "<unset>"))
