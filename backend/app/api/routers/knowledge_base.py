from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.orm import Session

from app.api.deps.auth import get_current_user
from app.application.services.knowledge_base_service import KnowledgeBaseService
from app.infrastructure.db.session import get_db
from app.schemas.knowledge_base import KnowledgeBaseCaseResponse, ToggleCaseRequest

router = APIRouter()


@router.get("", response_model=list[KnowledgeBaseCaseResponse], summary="Список кейсов базы знаний")
def list_cases(db: Session = Depends(get_db), _=Depends(get_current_user)):
    return [KnowledgeBaseCaseResponse.model_validate(item) for item in KnowledgeBaseService(db).list_cases()]


@router.get("/{case_id}", response_model=KnowledgeBaseCaseResponse, summary="Получить кейс")
def get_case(case_id: str, db: Session = Depends(get_db), _=Depends(get_current_user)):
    case = KnowledgeBaseService(db).get_case(case_id)
    if not case:
        raise HTTPException(status_code=404, detail="Кейс не найден")
    return KnowledgeBaseCaseResponse.model_validate(case)


@router.post("/{case_id}/toggle", summary="Активировать или деактивировать кейс")
def toggle_case(case_id: str, payload: ToggleCaseRequest, db: Session = Depends(get_db), _=Depends(get_current_user)):
    try:
        return KnowledgeBaseService(db).toggle_case(case_id, payload.is_active)
    except ValueError as exc:
        raise HTTPException(status_code=404, detail=str(exc)) from exc


@router.get("/search/similar", response_model=list[KnowledgeBaseCaseResponse], summary="Поиск похожих кейсов")
def search_similar(q: str = Query(..., min_length=2), db: Session = Depends(get_db), _=Depends(get_current_user)):
    return [KnowledgeBaseCaseResponse.model_validate(item) for item in KnowledgeBaseService(db).search(q)]
