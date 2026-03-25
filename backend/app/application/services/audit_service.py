from sqlalchemy.orm import Session

from app.models.entities import AuditLog, User


class AuditService:
    def __init__(self, db: Session):
        self.db = db

    def log(self, *, actor: User | None, entity_type: str, entity_id: str, action: str, details: dict | None = None) -> None:
        self.db.add(
            AuditLog(
                actor_user_id=actor.id if actor else None,
                entity_type=entity_type,
                entity_id=entity_id,
                action=action,
                details=details or {},
            )
        )
