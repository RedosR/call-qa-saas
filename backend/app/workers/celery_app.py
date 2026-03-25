from celery import Celery

from app.config import settings


celery_app = Celery("call_qa_workers", broker=settings.redis_url, backend=settings.redis_url)
celery_app.conf.update(
    task_serializer="json",
    accept_content=["json"],
    result_serializer="json",
    timezone="Asia/Yekaterinburg",
    enable_utc=False,
    task_routes={
        "app.workers.tasks.process_call_pipeline": {"queue": "calls"},
        "app.workers.tasks.retry_analysis": {"queue": "analysis"},
    },
)
