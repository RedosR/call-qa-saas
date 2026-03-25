from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from app.api.deps.auth import get_current_user
from app.application.services.dashboard_service import DashboardService
from app.infrastructure.db.session import get_db
from app.schemas.dashboard import LeaderboardItem, SummaryStatsResponse, TrendPoint, WeakSpotItem

router = APIRouter()


@router.get("/summary", response_model=SummaryStatsResponse, summary="Сводная статистика")
def summary(db: Session = Depends(get_db), _=Depends(get_current_user)):
    return SummaryStatsResponse.model_validate(DashboardService(db).summary())


@router.get("/leaderboard", response_model=list[LeaderboardItem], summary="Рейтинг менеджеров")
def leaderboard(db: Session = Depends(get_db), _=Depends(get_current_user)):
    return [LeaderboardItem.model_validate(item) for item in DashboardService(db).leaderboard()]


@router.get("/weak-spots", response_model=list[WeakSpotItem], summary="Слабые критерии команды")
def weak_spots(db: Session = Depends(get_db), _=Depends(get_current_user)):
    return [WeakSpotItem.model_validate(item) for item in DashboardService(db).weak_spots()]


@router.get("/trends", response_model=list[TrendPoint], summary="Динамика по периодам")
def trends(db: Session = Depends(get_db), _=Depends(get_current_user)):
    return [TrendPoint.model_validate(item) for item in DashboardService(db).trends()]
