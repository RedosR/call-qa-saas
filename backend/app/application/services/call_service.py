from __future__ import annotations

from sqlalchemy import select
from sqlalchemy.orm import Session

from app.application.services.audit_service import AuditService
from app.application.services.providers_factory import ProvidersFactory
from app.models.entities import CallRecord, CallTag, Tag, User
from app.models.enums import CALL_STATUS_LABELS, CallStatus
from app.workers.tasks import process_call_pipeline

ALLOWED_MIME = {"audio/mpeg", "audio/wav", "audio/x-wav", "audio/mp3"}


class CallService:
    def __init__(self, db: Session) -> None:
        self.db = db
        self.storage = ProvidersFactory.storage()

    def upload_call(
        self,
        *,
        uploaded_by: User,
        manager_id: str,
        filename: str,
        mime_type: str,
        content: bytes,
    ) -> CallRecord:
        if mime_type not in ALLOWED_MIME:
            raise ValueError("Поддерживаются только аудиофайлы MP3/WAV.")
        if len(content) > 50 * 1024 * 1024:
            raise ValueError("Размер файла превышает 50 МБ.")

        storage_key = self.storage.save(filename, content)
        call = CallRecord(
            manager_id=manager_id,
            uploaded_by_id=uploaded_by.id,
            filename=filename,
            storage_path=self.storage.get_path(storage_key),
            mime_type=mime_type,
            status=CallStatus.queued,
            status_message_ru=CALL_STATUS_LABELS[CallStatus.queued],
        )
        self.db.add(call)
        AuditService(self.db).log(
            actor=uploaded_by,
            entity_type="call_record",
            entity_id=str(call.id),
            action="upload_call",
            details={"filename": filename, "manager_id": manager_id},
        )
        self.db.commit()
        self.db.refresh(call)
        process_call_pipeline.delay(str(call.id))
        return call

    def list_calls(self) -> list[CallRecord]:
        return self.db.execute(select(CallRecord).order_by(CallRecord.call_datetime.desc())).scalars().all()

    def get_call(self, call_id: str) -> CallRecord | None:
        return self.db.get(CallRecord, call_id)

    def delete_call(self, call_id: str) -> bool:
        call = self.db.get(CallRecord, call_id)
        if not call:
            return False
        AuditService(self.db).log(
            actor=None,
            entity_type="call_record",
            entity_id=str(call.id),
            action="delete_call",
        )
        self.db.delete(call)
        self.db.commit()
        return True

    def retry_processing(self, call_id: str) -> CallRecord | None:
        call = self.db.get(CallRecord, call_id)
        if not call:
            return None
        call.status = CallStatus.queued
        call.status_message_ru = "Повторная обработка поставлена в очередь"
        AuditService(self.db).log(
            actor=None,
            entity_type="call_record",
            entity_id=str(call.id),
            action="retry_processing",
        )
        self.db.commit()
        # idempotency: задача всегда использует один call_id, что защищает от дублей на уровне сервиса
        process_call_pipeline.delay(str(call.id))
        return call

    def assign_tag(self, call_id: str, tag_id: str) -> None:
        exists = self.db.execute(
            select(CallTag).where(CallTag.call_id == call_id, CallTag.tag_id == tag_id)
        ).scalar_one_or_none()
        if exists:
            return
        self.db.add(CallTag(call_id=call_id, tag_id=tag_id))
        self.db.commit()

    def create_tag(self, name: str, color: str) -> Tag:
        tag = Tag(name=name, color=color)
        self.db.add(tag)
        self.db.commit()
        self.db.refresh(tag)
        return tag
