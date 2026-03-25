from __future__ import annotations

from sqlalchemy import func, select
from sqlalchemy.orm import Session

from app.application.services.prompt_builder import build_analysis_prompt
from app.application.services.providers_factory import ProvidersFactory
from app.application.services.retrieval_service import RetrievalService
from app.config import settings
from app.models.entities import (
    AnalysisCriterionScore,
    AnalysisVersion,
    CallAnalysis,
    CallRecord,
    CallTranscript,
    EvaluationCriterion,
    KnowledgeBaseCase,
    SimilarCaseLink,
    TranscriptSegment,
)
from app.models.enums import CALL_STATUS_LABELS, CallStatus
from app.schemas.analysis import AnalysisLLMResult


class AnalysisService:
    def __init__(self, db: Session) -> None:
        self.db = db
        self.llm = ProvidersFactory.llm_analysis()
        self.retrieval_service = RetrievalService(db)

    def analyze_call(self, call_id: str) -> CallAnalysis | None:
        call = self.db.get(CallRecord, call_id)
        if not call:
            return None
        transcript = self.db.execute(select(CallTranscript).where(CallTranscript.call_id == call.id)).scalar_one_or_none()
        if not transcript:
            call.status = CallStatus.failed
            call.status_message_ru = "Ошибка: не найдена расшифровка"
            self.db.commit()
            return None

        segments = self.db.execute(
            select(TranscriptSegment).where(TranscriptSegment.transcript_id == transcript.id).order_by(TranscriptSegment.start_sec)
        ).scalars().all()
        criteria = self.db.execute(
            select(EvaluationCriterion).where(EvaluationCriterion.is_active.is_(True)).order_by(EvaluationCriterion.order_index)
        ).scalars().all()
        similar_cases = self.retrieval_service.find_similar_cases(transcript.full_text)

        prompt = build_analysis_prompt(call.manager.full_name, segments, criteria, similar_cases)
        result = self._analyze_with_retries(prompt, retries=2)
        if not result:
            call.status = CallStatus.failed
            call.status_message_ru = "Ошибка: не удалось получить валидный анализ"
            self.db.commit()
            return None

        next_version = (self.db.execute(select(func.max(AnalysisVersion.version_number)).where(AnalysisVersion.call_id == call.id)).scalar() or 0) + 1
        version = AnalysisVersion(
            call_id=call.id,
            version_number=next_version,
            source="auto",
            prompt_template_ru=prompt,
            response_json=result.model_dump(),
            provenance={"provider": "mock", "retrieved_cases_count": len(similar_cases)},
        )
        self.db.add(version)
        self.db.flush()

        analysis = CallAnalysis(
            call_id=call.id,
            analysis_version_id=version.id,
            manager_name=result.manager_name,
            overall_score=result.overall_score,
            sales_readiness_score=result.sales_readiness_score,
            client_interest_level=result.client_interest_level,
            churn_risk=result.churn_risk,
            close_probability=result.close_probability,
            summary=result.summary,
            strengths=result.strengths,
            weaknesses=result.weaknesses,
            missed_opportunities=result.missed_opportunities,
            bad_phrases=result.bad_phrases,
            replacement_phrases=result.replacement_phrases,
            key_questions_to_ask=result.key_questions_to_ask,
            needs_manual_review=any(item.manual_review_required for item in result.criteria_scores),
            llm_trace={"prompt_excerpt": prompt[:1500], "template": "default_ru_v1"},
        )
        self.db.add(analysis)
        self.db.flush()

        criteria_by_code = {c.code: c for c in criteria}
        for score in result.criteria_scores:
            criterion = criteria_by_code.get(score.criterion_code)
            if not criterion:
                continue
            self.db.add(
                AnalysisCriterionScore(
                    analysis_id=analysis.id,
                    criterion_id=criterion.id,
                    score=score.score,
                    short_reason=score.reason,
                    evidence_snippets=score.evidence,
                    strengths=[score.reason] if score.score >= 7 else [],
                    weaknesses=[score.reason] if score.score < 7 else [],
                    recommendation=score.recommendation,
                    suggested_better_phrase=score.better_phrase,
                    confidence=score.confidence,
                    needs_manual_review=score.manual_review_required,
                )
            )

        for case in similar_cases:
            self.db.add(
                SimilarCaseLink(
                    analysis_id=analysis.id,
                    knowledge_case_id=case.id,
                    similarity_score=0.82,
                    reason_ru=f"Кейс '{case.title}' был похож по формулировкам возражений.",
                )
            )

        call.status = CallStatus.completed
        call.status_message_ru = CALL_STATUS_LABELS[CallStatus.completed]
        call.overall_score = result.overall_score
        call.needs_manual_review = analysis.needs_manual_review or (result.overall_score < settings.confidence_threshold_manual_review * 10)
        self.db.commit()
        self.db.refresh(analysis)
        return analysis

    def _analyze_with_retries(self, prompt: str, retries: int) -> AnalysisLLMResult | None:
        for _ in range(retries + 1):
            try:
                return self.llm.analyze(prompt)
            except Exception:
                continue
        return None

    def compare_versions(self, call_id: str) -> dict:
        versions = self.db.execute(
            select(AnalysisVersion).where(AnalysisVersion.call_id == call_id).order_by(AnalysisVersion.version_number.asc())
        ).scalars().all()
        auto_v = next((v for v in versions if v.source == "auto"), None)
        manual_v = next((v for v in versions if v.source == "manual"), None)
        return {
            "call_id": call_id,
            "auto_version": auto_v.response_json if auto_v else {},
            "manual_version": manual_v.response_json if manual_v else None,
        }

    def search_similar_cases(self, query: str) -> list[KnowledgeBaseCase]:
        return self.retrieval_service.find_similar_cases(query)
