from sqlalchemy import func, select
from sqlalchemy.orm import Session

from app.models.entities import AnalysisCriterionScore, CallAnalysis, CallRecord, EvaluationCriterion, ManagerProfile


class ManagerService:
    def __init__(self, db: Session) -> None:
        self.db = db

    def list_managers(self) -> list[dict]:
        rows = self.db.execute(select(ManagerProfile)).scalars().all()
        return [
            {
                "id": str(m.id),
                "full_name": m.full_name,
                "position": m.position,
                "team": m.team.name if m.team else None,
            }
            for m in rows
        ]

    def stats(self, manager_id: str) -> dict:
        manager = self.db.get(ManagerProfile, manager_id)
        if not manager:
            raise ValueError("Менеджер не найден")
        total_calls = self.db.execute(select(func.count(CallRecord.id)).where(CallRecord.manager_id == manager_id)).scalar() or 0
        average_score = self.db.execute(
            select(func.avg(CallAnalysis.overall_score)).join(CallRecord, CallAnalysis.call_id == CallRecord.id).where(CallRecord.manager_id == manager_id)
        ).scalar() or 0
        weak_query = (
            select(EvaluationCriterion.name, func.avg(AnalysisCriterionScore.score))
            .join(AnalysisCriterionScore, AnalysisCriterionScore.criterion_id == EvaluationCriterion.id)
            .join(CallAnalysis, CallAnalysis.id == AnalysisCriterionScore.analysis_id)
            .join(CallRecord, CallRecord.id == CallAnalysis.call_id)
            .where(CallRecord.manager_id == manager_id)
            .group_by(EvaluationCriterion.name)
            .order_by(func.avg(AnalysisCriterionScore.score).asc())
            .limit(3)
        )
        weak = [w[0] for w in self.db.execute(weak_query).all()]
        return {
            "manager_id": str(manager.id),
            "manager_name": manager.full_name,
            "total_calls": int(total_calls),
            "average_score": round(float(average_score), 2),
            "weak_criteria": weak,
        }
