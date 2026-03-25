from sqlalchemy import or_, select
from sqlalchemy.orm import Session

from app.application.services.retrieval_service import RetrievalService
from app.models.entities import KnowledgeBaseCase


class KnowledgeBaseService:
    def __init__(self, db: Session) -> None:
        self.db = db
        self.retrieval = RetrievalService(db)

    def list_cases(self) -> list[dict]:
        rows = self.db.execute(select(KnowledgeBaseCase).order_by(KnowledgeBaseCase.created_at.desc())).scalars().all()
        return [self._map_case(c) for c in rows]

    def get_case(self, case_id: str) -> dict | None:
        case = self.db.get(KnowledgeBaseCase, case_id)
        return self._map_case(case) if case else None

    def toggle_case(self, case_id: str, is_active: bool) -> dict:
        case = self.db.get(KnowledgeBaseCase, case_id)
        if not case:
            raise ValueError("Кейс не найден")
        case.is_active = is_active
        self.db.commit()
        return {"message": "Статус кейса обновлён"}

    def search(self, query: str) -> list[dict]:
        direct = self.db.execute(
            select(KnowledgeBaseCase).where(
                or_(
                    KnowledgeBaseCase.title.ilike(f"%{query}%"),
                    KnowledgeBaseCase.situation.ilike(f"%{query}%"),
                    KnowledgeBaseCase.recommendation.ilike(f"%{query}%"),
                )
            )
        ).scalars().all()
        if direct:
            return [self._map_case(c) for c in direct]
        similar = self.retrieval.find_similar_cases(query, limit=5)
        return [self._map_case(c) for c in similar]

    @staticmethod
    def _map_case(case: KnowledgeBaseCase) -> dict:
        return {
            "id": str(case.id),
            "title": case.title,
            "situation": case.situation,
            "bad_example": case.bad_example,
            "good_example": case.good_example,
            "recommendation": case.recommendation,
            "tags": case.tags,
            "is_active": case.is_active,
        }
