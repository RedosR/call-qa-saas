from sqlalchemy import select
from sqlalchemy.orm import Session

from app.application.services.audit_service import AuditService
from app.application.services.providers_factory import ProvidersFactory
from app.models.entities import (
    AnalysisVersion,
    CallAnalysis,
    KnowledgeBaseCase,
    ManualReview,
    User,
    VerifiedFeedback,
)
from app.models.enums import FeedbackStatus, ReviewDecision
from app.schemas.analysis import ManualUpdateScoresRequest


class ReviewService:
    def __init__(self, db: Session) -> None:
        self.db = db
        self.embedding = ProvidersFactory.embedding()

    def manual_update_scores(self, analysis_id: str, reviewer: User, payload: ManualUpdateScoresRequest) -> dict:
        analysis = self.db.get(CallAnalysis, analysis_id)
        if not analysis:
            raise ValueError("Анализ не найден")

        review = ManualReview(
            analysis_id=analysis_id,
            reviewer_id=reviewer.id,
            summary=payload.summary,
            corrected_scores={item.criterion_code: item.model_dump() for item in payload.items},
            decision=ReviewDecision.pending,
        )
        self.db.add(review)
        self.db.flush()

        next_version = (self.db.execute(select(AnalysisVersion.version_number).where(AnalysisVersion.call_id == analysis.call_id).order_by(AnalysisVersion.version_number.desc())).scalars().first() or 0) + 1
        manual_json = analysis.llm_trace.copy()
        manual_json["manual_update"] = payload.model_dump()
        self.db.add(
            AnalysisVersion(
                call_id=analysis.call_id,
                version_number=next_version,
                source="manual",
                response_json=manual_json,
                provenance={"review_id": str(review.id)},
            )
        )
        AuditService(self.db).log(
            actor=reviewer,
            entity_type="call_analysis",
            entity_id=str(analysis.id),
            action="manual_update_scores",
            details={"manual_review_id": str(review.id)},
        )
        self.db.commit()
        return {"manual_review_id": str(review.id), "message": "Ручная правка сохранена как новая версия анализа"}

    def approve_feedback(self, analysis_id: str, manual_review_id: str) -> dict:
        review = self.db.get(ManualReview, manual_review_id)
        if not review or str(review.analysis_id) != analysis_id:
            raise ValueError("Ручная проверка не найдена")
        review.decision = ReviewDecision.approved
        feedback = VerifiedFeedback(
            manual_review_id=review.id,
            analysis_id=review.analysis_id,
            status=FeedbackStatus.approved,
            feedback_text=review.summary,
            better_phrase=self._extract_better_phrase(review.corrected_scores),
        )
        self.db.add(feedback)
        self.db.flush()

        case = KnowledgeBaseCase(
            title="Подтверждённый кейс из ручной проверки",
            situation=review.summary,
            bad_example="Недостаточная отработка возражения",
            good_example=feedback.better_phrase or "Уточнить потребность и предложить следующий шаг",
            recommendation="Использовать подтверждённую формулировку в похожих звонках.",
            tags=["verified", "manual_review"],
            embedding=self.embedding.embed_text(review.summary),
            source_feedback_id=feedback.id,
        )
        self.db.add(case)
        feedback.is_converted_to_case = True
        AuditService(self.db).log(
            actor=None,
            entity_type="manual_review",
            entity_id=str(review.id),
            action="approve_feedback",
            details={"analysis_id": str(review.analysis_id)},
        )
        self.db.commit()
        return {"message": "Обратная связь подтверждена и добавлена в базу знаний"}

    def reject_feedback(self, analysis_id: str, manual_review_id: str) -> dict:
        review = self.db.get(ManualReview, manual_review_id)
        if not review or str(review.analysis_id) != analysis_id:
            raise ValueError("Ручная проверка не найдена")
        review.decision = ReviewDecision.rejected
        self.db.add(
            VerifiedFeedback(
                manual_review_id=review.id,
                analysis_id=review.analysis_id,
                status=FeedbackStatus.rejected,
                feedback_text=review.summary,
            )
        )
        AuditService(self.db).log(
            actor=None,
            entity_type="manual_review",
            entity_id=str(review.id),
            action="reject_feedback",
            details={"analysis_id": str(review.analysis_id)},
        )
        self.db.commit()
        return {"message": "Обратная связь отклонена"}

    @staticmethod
    def _extract_better_phrase(corrected_scores: dict) -> str | None:
        for item in corrected_scores.values():
            phrase = item.get("better_phrase")
            if phrase:
                return phrase
        return None
