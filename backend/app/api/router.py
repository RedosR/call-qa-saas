from fastapi import APIRouter

from app.api.routers import analysis, auth, calls, comments, criteria, dashboard, exports, knowledge_base, managers, tags, transcripts

api_router = APIRouter(prefix="/api/v1")
api_router.include_router(auth.router, prefix="/auth", tags=["Авторизация"])
api_router.include_router(calls.router, prefix="/calls", tags=["Звонки"])
api_router.include_router(transcripts.router, prefix="/transcripts", tags=["Расшифровки"])
api_router.include_router(analysis.router, prefix="/analysis", tags=["Анализ"])
api_router.include_router(managers.router, prefix="/managers", tags=["Менеджеры"])
api_router.include_router(criteria.router, prefix="/criteria", tags=["Критерии"])
api_router.include_router(dashboard.router, prefix="/dashboard", tags=["Дашборд"])
api_router.include_router(knowledge_base.router, prefix="/knowledge-base", tags=["База знаний"])
api_router.include_router(comments.router, prefix="/comments", tags=["Комментарии"])
api_router.include_router(tags.router, prefix="/tags", tags=["Теги"])
api_router.include_router(exports.router, prefix="/exports", tags=["Экспорт"])
