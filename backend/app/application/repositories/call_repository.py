from sqlalchemy import select
from sqlalchemy.orm import Session

from app.models.entities import CallRecord


class CallRepository:
    def __init__(self, db: Session):
        self.db = db

    def get_by_id(self, call_id: str) -> CallRecord | None:
        return self.db.get(CallRecord, call_id)

    def list_all(self) -> list[CallRecord]:
        return self.db.execute(select(CallRecord).order_by(CallRecord.call_datetime.desc())).scalars().all()
