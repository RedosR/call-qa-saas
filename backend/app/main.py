from fastapi import FastAPI, Request
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse
from slowapi import Limiter
from slowapi.errors import RateLimitExceeded
from slowapi.middleware import SlowAPIMiddleware
from slowapi.util import get_remote_address

from app.api.router import api_router
from app.config import settings
from app.infrastructure.logging.logger import setup_logging


setup_logging()
limiter = Limiter(key_func=get_remote_address)

app = FastAPI(
    title=settings.app_name,
    description="MVP SaaS для анализа качества звонков менеджеров. Все пользовательские описания в API даны на русском языке.",
    version="0.1.0",
)
app.state.limiter = limiter
app.add_exception_handler(
    RateLimitExceeded,
    lambda request, exc: JSONResponse(status_code=429, content={"detail": "Слишком много запросов. Повторите позже."}),
)
app.add_middleware(SlowAPIMiddleware)
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)
app.include_router(api_router)


@app.get("/", summary="Проверка доступности сервиса")
@limiter.limit("20/minute")
def health(_: Request):
    return {"message": "Сервис контроля качества звонков работает"}
