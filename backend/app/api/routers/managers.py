from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from app.api.deps.auth import get_current_user
from app.application.services.manager_service import ManagerService
from app.infrastructure.db.session import get_db
from app.schemas.managers import ManagerResponse, ManagerStatsResponse

router = APIRouter()


@router.get("", response_model=list[ManagerResponse], summary="Список менеджеров")
def list_managers(db: Session = Depends(get_db), _=Depends(get_current_user)):
    return [ManagerResponse.model_validate(item) for item in ManagerService(db).list_managers()]


@router.get("/{manager_id}/stats", response_model=ManagerStatsResponse, summary="Статистика менеджера")
def manager_stats(manager_id: str, db: Session = Depends(get_db), _=Depends(get_current_user)):
    try:
        return ManagerStatsResponse.model_validate(ManagerService(db).stats(manager_id))
    except ValueError as exc:
        raise HTTPException(status_code=404, detail=str(exc)) from exc
