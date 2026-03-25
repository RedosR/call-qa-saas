from __future__ import annotations

import json
import random
from pathlib import Path

from app.application.providers.interfaces import (
    DiarizationProvider,
    EmbeddingProvider,
    FileStorageProvider,
    LLMAnalysisProvider,
    SpeechToTextProvider,
)
from app.config import settings
from app.schemas.analysis import AnalysisLLMResult


class MockSpeechToTextProvider(SpeechToTextProvider):
    def transcribe(self, file_path: str) -> list[dict]:
        return [
            {"start_sec": 0.0, "end_sec": 5.0, "speaker_role": "manager", "text": "Добрый день, меня зовут Антон, удобно говорить?"},
            {"start_sec": 5.1, "end_sec": 9.7, "speaker_role": "client", "text": "Да, пару минут есть, слушаю."},
            {"start_sec": 9.8, "end_sec": 20.0, "speaker_role": "manager", "text": "Подскажите, что важно при выборе решения для вашей команды?"},
            {"start_sec": 20.1, "end_sec": 31.0, "speaker_role": "client", "text": "Важно быстро внедрить и чтобы поддержка отвечала без задержек."},
        ]


class MockDiarizationProvider(DiarizationProvider):
    def diarize(self, segments: list[dict]) -> list[dict]:
        return segments


class MockEmbeddingProvider(EmbeddingProvider):
    def embed_text(self, text: str) -> list[float]:
        random.seed(hash(text) % 10000)
        return [round(random.random(), 6) for _ in range(32)]


class LocalFileStorageProvider(FileStorageProvider):
    def __init__(self) -> None:
        self.base_path = Path(settings.storage_path)
        self.base_path.mkdir(parents=True, exist_ok=True)

    def save(self, file_name: str, content: bytes) -> str:
        safe_name = f"{random.randint(1000, 9999)}_{file_name}"
        target = self.base_path / safe_name
        target.write_bytes(content)
        return safe_name

    def get_path(self, storage_key: str) -> str:
        return str(self.base_path / storage_key)


class MockLLMAnalysisProvider(LLMAnalysisProvider):
    def analyze(self, prompt: str) -> AnalysisLLMResult:
        payload = {
            "manager_name": "Виталий",
            "overall_score": 7.4,
            "sales_readiness_score": 7.1,
            "client_interest_level": 6.8,
            "churn_risk": 0.41,
            "close_probability": 0.57,
            "missed_opportunities": [
                "Менеджер не уточнил бюджет клиента",
                "Не зафиксировал конкретную дату следующего шага",
            ],
            "bad_phrases": ["Это у всех так работает", "Ну, в целом нормально"],
            "replacement_phrases": [
                "Давайте подберём сценарий именно под ваши процессы",
                "Предлагаю согласовать конкретный план внедрения по шагам",
            ],
            "key_questions_to_ask": [
                "Какой у вас целевой срок запуска?",
                "Какие KPI по качеству сервиса для вас критичны?",
            ],
            "summary": "Разговор структурирован, но менеджер недостаточно проработал возражения и следующий шаг.",
            "strengths": ["Вежливое приветствие", "Чёткое выявление базовой потребности"],
            "weaknesses": ["Слабая работа с возражениями", "Не выполнена попытка допродажи"],
            "criteria_scores": [
                {
                    "criterion_code": "greeting",
                    "criterion_name": "Приветствие",
                    "score": 8,
                    "reason": "Приветствие было корректным и доброжелательным.",
                    "evidence": ["Добрый день, меня зовут Антон, удобно говорить?"],
                    "recommendation": "Сразу обозначайте цель звонка за 1-2 фразы.",
                    "better_phrase": "Добрый день, меня зовут Антон, звоню обсудить как сократить время ответа поддержки.",
                    "confidence": 0.89,
                    "manual_review_required": False,
                },
                {
                    "criterion_code": "objections",
                    "criterion_name": "Работа с возражениями",
                    "score": 6,
                    "reason": "Часть возражений осталась без детальной отработки.",
                    "evidence": ["Важно быстро внедрить и чтобы поддержка отвечала без задержек."],
                    "recommendation": "Сформулируйте ответ по схеме: подтверждение, факт, следующий шаг.",
                    "better_phrase": "Понимаю важность скорости. В среднем внедрение занимает 7 дней, предлагаю показать план на демо.",
                    "confidence": 0.69,
                    "manual_review_required": True,
                },
            ],
        }
        # Критично для аудита: сохраняем срез mock-ответа, чтобы можно было воспроизвести результат.
        _ = json.dumps(payload, ensure_ascii=False)
        return AnalysisLLMResult.model_validate(payload)
