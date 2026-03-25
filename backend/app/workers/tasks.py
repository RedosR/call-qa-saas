from app.application.services.call_processing_service import CallProcessingService
from app.infrastructure.db.session import SessionLocal
from app.workers.celery_app import celery_app


@celery_app.task(name="app.workers.tasks.process_call_pipeline", bind=True, max_retries=3, default_retry_delay=10)
def process_call_pipeline(self, call_id: str):
    db = SessionLocal()
    try:
        service = CallProcessingService(db)
        service.run_transcription(call_id)
        service.run_analysis(call_id)
        return {"status": "ok", "call_id": call_id}
    except Exception as exc:  # pragma: no cover
        raise self.retry(exc=exc)
    finally:
        db.close()


@celery_app.task(name="app.workers.tasks.retry_analysis", bind=True, max_retries=2, default_retry_delay=10)
def retry_analysis(self, call_id: str):
    db = SessionLocal()
    try:
        service = CallProcessingService(db)
        service.run_analysis(call_id)
    except Exception as exc:  # pragma: no cover
        raise self.retry(exc=exc)
    finally:
        db.close()
