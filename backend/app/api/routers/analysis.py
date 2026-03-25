from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy import select
from sqlalchemy.orm import Session

from app.api.deps.auth import get_current_user
from app.application.services.analysis_service import AnalysisService
from app.application.services.review_service import ReviewService
from app.infrastructure.db.session import get_db
from app.models.entities import AnalysisCriterionScore, CallAnalysis, EvaluationCriterion, SimilarCaseLink
from app.schemas.analysis import (
    AnalysisResponse,
    CompareVersionsResponse,
    ManualUpdateScoresRequest,
    RerunAnalysisRequest,
)

router = APIRouter()


@router.get("/{call_id}", response_model=AnalysisResponse, summary="Получить анализ звонка")
def get_analysis(call_id: str, db: Session = Depends(get_db), _=Depends(get_current_user)):
    analysis = db.execute(select(CallAnalysis).where(CallAnalysis.call_id == call_id).order_by(CallAnalysis.created_at.desc())).scalars().first()
    if not analysis:
        raise HTTPException(status_code=404, detail="Анализ не найден")
    criteria_scores = []
    rows = db.execute(
        select(AnalysisCriterionScore, EvaluationCriterion)
        .join(EvaluationCriterion, EvaluationCriterion.id == AnalysisCriterionScore.criterion_id)
        .where(AnalysisCriterionScore.analysis_id == analysis.id)
    ).all()
    for score, criterion in rows:
        criteria_scores.append(
            {
                "criterion_code": criterion.code,
                "criterion_name": criterion.name,
                "score": score.score,
                "reason": score.short_reason,
                "evidence": score.evidence_snippets,
                "recommendation": score.recommendation,
                "better_phrase": score.suggested_better_phrase,
                "confidence": score.confidence,
                "manual_review_required": score.needs_manual_review,
            }
        )
    return AnalysisResponse(
        analysis_id=str(analysis.id),
        call_id=call_id,
        manager_name=analysis.manager_name,
        overall_score=analysis.overall_score,
        sales_readiness_score=analysis.sales_readiness_score,
        client_interest_level=analysis.client_interest_level,
        churn_risk=analysis.churn_risk,
        close_probability=analysis.close_probability,
        missed_opportunities=analysis.missed_opportunities,
        bad_phrases=analysis.bad_phrases,
        replacement_phrases=analysis.replacement_phrases,
        key_questions_to_ask=analysis.key_questions_to_ask,
        summary=analysis.summary,
        strengths=analysis.strengths,
        weaknesses=analysis.weaknesses,
        criteria_scores=criteria_scores,
        needs_manual_review=analysis.needs_manual_review,
    )


@router.post("/{call_id}/rerun", summary="Повторно запустить анализ")
def rerun_analysis(call_id: str, _: RerunAnalysisRequest, db: Session = Depends(get_db), _user=Depends(get_current_user)):
    service = AnalysisService(db)
    analysis = service.analyze_call(call_id)
    if not analysis:
        raise HTTPException(status_code=404, detail="Не удалось выполнить анализ")
    return {"message": "Анализ выполнен повторно", "analysis_id": str(analysis.id)}


@router.get("/{call_id}/compare", response_model=CompareVersionsResponse, summary="Сравнить версии анализа")
def compare_versions(call_id: str, db: Session = Depends(get_db), _=Depends(get_current_user)):
    service = AnalysisService(db)
    return CompareVersionsResponse.model_validate(service.compare_versions(call_id))


@router.post("/{analysis_id}/manual-update", summary="Ручная корректировка оценок")
def manually_update_scores(
    analysis_id: str,
    payload: ManualUpdateScoresRequest,
    db: Session = Depends(get_db),
    current=Depends(get_current_user),
):
    service = ReviewService(db)
    try:
        return service.manual_update_scores(analysis_id, current, payload)
    except ValueError as exc:
        raise HTTPException(status_code=404, detail=str(exc)) from exc


@router.post("/{analysis_id}/approve-feedback", summary="Подтвердить обратную связь")
def approve_feedback(
    analysis_id: str,
    manual_review_id: str = Query(...),
    db: Session = Depends(get_db),
    _=Depends(get_current_user),
):
    service = ReviewService(db)
    try:
        return service.approve_feedback(analysis_id, manual_review_id)
    except ValueError as exc:
        raise HTTPException(status_code=404, detail=str(exc)) from exc


@router.post("/{analysis_id}/reject-feedback", summary="Отклонить обратную связь")
def reject_feedback(
    analysis_id: str,
    manual_review_id: str = Query(...),
    db: Session = Depends(get_db),
    _=Depends(get_current_user),
):
    service = ReviewService(db)
    try:
        return service.reject_feedback(analysis_id, manual_review_id)
    except ValueError as exc:
        raise HTTPException(status_code=404, detail=str(exc)) from exc


@router.get("/{analysis_id}/similar-cases", summary="Список использованных похожих кейсов")
def used_similar_cases(analysis_id: str, db: Session = Depends(get_db), _=Depends(get_current_user)):
    links = db.execute(select(SimilarCaseLink).where(SimilarCaseLink.analysis_id == analysis_id)).scalars().all()
    return [
        {
            "case_id": str(item.knowledge_case_id),
            "similarity_score": item.similarity_score,
            "reason": item.reason_ru,
        }
        for item in links
    ]
