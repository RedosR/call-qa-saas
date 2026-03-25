# Контроль качества звонков (MVP SaaS)

## 1) Описание проекта

`Контроль качества звонков` — MVP SaaS для руководителя продаж и аналитика качества.
Система загружает записи разговоров, строит расшифровку с ролями `менеджер/клиент`,
анализирует звонок по критериям, показывает слабые места, рекомендации и лучшие формулировки.

Ключевая часть: реалистичный feedback loop без unsafe fine-tuning:
- ручные правки создают новую версию анализа;
- подтверждённые правки попадают в `verified feedback`;
- подтверждённые кейсы попадают в `knowledge base`;
- при новом анализе выполняется retrieval похожих кейсов;
- в результате сохраняется traceability/provenance.

## 2) Архитектура

### Backend
- FastAPI + SQLAlchemy 2 + Alembic
- Celery + Redis для фоновой обработки
- PostgreSQL
- Структура: `api / application / domain / infrastructure / workers / models / schemas / tests`
- Provider abstractions:
  - `SpeechToTextProvider`
  - `DiarizationProvider`
  - `LLMAnalysisProvider`
  - `EmbeddingProvider`
  - `FileStorageProvider`
- Для локального запуска включён demo mode с mock-провайдерами.

### Frontend
- Next.js (App Router) + TypeScript + Tailwind
- React Query + Zustand
- Recharts
- Все пользовательские тексты на русском.

### Инфраструктура
- Docker + docker-compose
- Отдельные контейнеры: `frontend`, `backend`, `worker`, `postgres`, `redis`.

## 3) Стек

- Frontend: Next.js, TypeScript, Tailwind, React Query, Zustand, Recharts
- Backend: FastAPI, SQLAlchemy, Pydantic, Alembic, Celery, Redis, PostgreSQL
- Infra: Docker, docker-compose, OpenAPI/Swagger, structured logging

## 4) Локальный запуск (без Docker)

### Backend
1. `cd backend`
2. `python -m venv .venv`
3. Windows: `.venv\Scripts\activate`
4. `pip install -r requirements.txt`
5. Создайте `.env` из `../.env.example`
6. Примените миграции:
   - `alembic upgrade head`
7. Заполните demo-данными:
   - `python scripts/seed_demo.py`
8. Запуск API:
   - `uvicorn app.main:app --reload --host 0.0.0.0 --port 8000`

### Worker
В отдельной консоли:
- `cd backend`
- `celery -A app.workers.celery_app.celery_app worker -Q calls,analysis -l info`

### Frontend
1. `cd frontend`
2. `npm install`
3. `npm run dev`
4. Откройте `http://localhost:3000`

## 5) Запуск через Docker

1. Скопируйте `.env.example` в `.env`
2. `docker compose up --build`
3. Примените миграции в backend-контейнере:
   - `docker compose exec backend alembic upgrade head`
4. Заполните demo-данными:
   - `docker compose exec backend python scripts/seed_demo.py`
5. Сервисы:
   - Frontend: `http://localhost:3000`
   - Backend docs: `http://localhost:8000/docs`

## 6) Demo mode

В demo mode используются mock-провайдеры:
- Mock STT и diarization (предзаполненные сегменты);
- Mock LLM анализ (валидируемый JSON-результат на русском);
- Mock embeddings для retrieval.

Параметры включаются в `.env`:
- `DEMO_MODE=true`
- `LLM_PROVIDER=mock`
- `STT_PROVIDER=mock`
- `DIARIZATION_PROVIDER=mock`
- `EMBEDDING_PROVIDER=mock`

## 7) Как подключить production providers

1. Реализуйте классы по интерфейсам в `backend/app/application/providers/interfaces.py`
2. Подключите их в `ProvidersFactory` (`backend/app/application/services/providers_factory.py`)
3. Добавьте нужные секреты/ключи в `.env`
4. Отключите demo mode: `DEMO_MODE=false`

## 8) API (основные группы)

- Auth: `/auth/login`, `/auth/refresh`, `/auth/me`
- Calls: `/calls/upload`, `/calls`, `/calls/{id}`, `/calls/{id}/retry`
- Transcripts: `/transcripts/{call_id}`, `/transcripts/{call_id}/search`
- Analysis: `/analysis/{call_id}`, `/analysis/{call_id}/rerun`, `/analysis/{call_id}/compare`, ручные правки/approve/reject
- Managers, Criteria, Dashboard, Knowledge Base, Comments, Tags, Exports

Swagger: `http://localhost:8000/docs`

## 9) Тесты

### Unit
- `pytest tests/unit -q`

### Integration
- `pytest tests/integration -q`

## 10) Demo доступ

- `lead@demo.ru / demo123`
- `admin@demo.ru / demo123`
- `qa@demo.ru / demo123`
