from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from app.api.deps.auth import get_current_user
from app.api.deps.rbac import require_roles
from app.application.services.criteria_service import CriteriaService
from app.infrastructure.db.session import get_db
from app.models.enums import UserRole
from app.schemas.criteria import (
    ChangeWeightsRequest,
    CreateCriterionRequest,
    CriterionResponse,
    ReorderCriteriaRequest,
    UpdateCriterionRequest,
)

router = APIRouter()


@router.get("", response_model=list[CriterionResponse], summary="Список критериев")
def list_criteria(db: Session = Depends(get_db), _=Depends(get_current_user)):
    return [CriterionResponse.model_validate(item) for item in CriteriaService(db).list_criteria()]


@router.post("", summary="Создать критерий")
def create_criterion(
    payload: CreateCriterionRequest,
    db: Session = Depends(get_db),
    _=Depends(require_roles(UserRole.admin, UserRole.team_lead)),
):
    return CriteriaService(db).create_criterion(payload)


@router.put("/{criterion_id}", summary="Обновить критерий")
def update_criterion(
    criterion_id: str,
    payload: UpdateCriterionRequest,
    db: Session = Depends(get_db),
    _=Depends(require_roles(UserRole.admin, UserRole.team_lead)),
):
    try:
        return CriteriaService(db).update_criterion(criterion_id, payload)
    except ValueError as exc:
        raise HTTPException(status_code=404, detail=str(exc)) from exc


@router.post("/reorder", summary="Изменить порядок критериев")
def reorder(
    payload: ReorderCriteriaRequest,
    db: Session = Depends(get_db),
    _=Depends(require_roles(UserRole.admin, UserRole.team_lead)),
):
    return CriteriaService(db).reorder(payload)


@router.post("/weights", summary="Изменить веса критериев")
def change_weights(
    payload: ChangeWeightsRequest,
    db: Session = Depends(get_db),
    _=Depends(require_roles(UserRole.admin, UserRole.team_lead)),
):
    return CriteriaService(db).change_weights(payload)
