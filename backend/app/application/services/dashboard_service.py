from sqlalchemy import and_, func, select
from sqlalchemy.orm import Session

from app.models.entities import AnalysisCriterionScore, CallAnalysis, CallRecord, EvaluationCriterion, ManagerProfile
from app.models.enums import CallStatus


class DashboardService:
    def __init__(self, db: Session) -> None:
        self.db = db

    def summary(self) -> dict:
        processed = self.db.execute(select(func.count(CallRecord.id)).where(CallRecord.status == CallStatus.completed)).scalar() or 0
        queued = self.db.execute(
            select(func.count(CallRecord.id)).where(CallRecord.status.in_([CallStatus.queued, CallStatus.transcribing, CallStatus.analyzing]))
        ).scalar() or 0
        avg = self.db.execute(select(func.avg(CallAnalysis.overall_score))).scalar() or 0
        manual_percent = self.db.execute(
            select(func.avg(func.cast(CallRecord.needs_manual_review, func.INTEGER)))
        ).scalar()
        return {
            "processed_calls": int(processed),
            "queued_calls": int(queued),
            "average_score": round(float(avg), 2),
            "manual_review_percent": round(float((manual_percent or 0) * 100), 2),
        }

    def leaderboard(self) -> list[dict]:
        query = (
            select(
                ManagerProfile.full_name,
                func.avg(CallAnalysis.overall_score).label("avg_score"),
                func.count(CallAnalysis.id).label("calls_count"),
            )
            .join(CallRecord, CallRecord.manager_id == ManagerProfile.id)
            .join(CallAnalysis, CallAnalysis.call_id == CallRecord.id)
            .group_by(ManagerProfile.full_name)
            .order_by(func.avg(CallAnalysis.overall_score).desc())
            .limit(10)
        )
        rows = self.db.execute(query).all()
        return [
            {"manager_name": r[0], "average_score": round(float(r[1] or 0), 2), "total_calls": int(r[2])}
            for r in rows
        ]

    def weak_spots(self) -> list[dict]:
        query = (
            select(EvaluationCriterion.name, func.avg(AnalysisCriterionScore.score).label("avg_score"))
            .join(AnalysisCriterionScore, AnalysisCriterionScore.criterion_id == EvaluationCriterion.id)
            .where(and_(EvaluationCriterion.is_active.is_(True)))
            .group_by(EvaluationCriterion.name)
            .order_by(func.avg(AnalysisCriterionScore.score).asc())
            .limit(5)
        )
        rows = self.db.execute(query).all()
        return [{"criterion_name": row[0], "average_score": round(float(row[1] or 0), 2)} for row in rows]

    def trends(self) -> list[dict]:
        query = (
            select(func.to_char(CallRecord.call_datetime, "YYYY-MM"), func.avg(CallAnalysis.overall_score), func.count(CallAnalysis.id))
            .join(CallAnalysis, CallAnalysis.call_id == CallRecord.id)
            .group_by(func.to_char(CallRecord.call_datetime, "YYYY-MM"))
            .order_by(func.to_char(CallRecord.call_datetime, "YYYY-MM"))
        )
        rows = self.db.execute(query).all()
        return [{"period": row[0], "average_score": round(float(row[1] or 0), 2), "calls_count": int(row[2])} for row in rows]
