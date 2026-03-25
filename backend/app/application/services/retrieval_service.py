from sqlalchemy import select
from sqlalchemy.orm import Session

from app.application.services.providers_factory import ProvidersFactory
from app.models.entities import KnowledgeBaseCase


class RetrievalService:
    def __init__(self, db: Session) -> None:
        self.db = db
        self.embedding_provider = ProvidersFactory.embedding()

    def find_similar_cases(self, query_text: str, limit: int = 3) -> list[KnowledgeBaseCase]:
        query_emb = self.embedding_provider.embed_text(query_text)
        cases = self.db.execute(
            select(KnowledgeBaseCase).where(KnowledgeBaseCase.is_active.is_(True)).limit(50)
        ).scalars().all()
        ranked = []
        for case in cases:
            case_emb = case.embedding or [0.0 for _ in range(len(query_emb))]
            sim = self._cosine(query_emb, case_emb)
            ranked.append((sim, case))
        ranked.sort(key=lambda x: x[0], reverse=True)
        return [item[1] for item in ranked[:limit]]

    @staticmethod
    def _cosine(a: list[float], b: list[float]) -> float:
        if not a or not b:
            return 0.0
        size = min(len(a), len(b))
        ab = sum(a[i] * b[i] for i in range(size))
        aa = sum(a[i] * a[i] for i in range(size))
        bb = sum(b[i] * b[i] for i in range(size))
        if aa == 0 or bb == 0:
            return 0.0
        return ab / ((aa ** 0.5) * (bb ** 0.5))
