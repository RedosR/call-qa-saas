from abc import ABC, abstractmethod

from app.schemas.analysis import AnalysisLLMResult


class SpeechToTextProvider(ABC):
    @abstractmethod
    def transcribe(self, file_path: str) -> list[dict]:
        raise NotImplementedError


class DiarizationProvider(ABC):
    @abstractmethod
    def diarize(self, segments: list[dict]) -> list[dict]:
        raise NotImplementedError


class LLMAnalysisProvider(ABC):
    @abstractmethod
    def analyze(self, prompt: str) -> AnalysisLLMResult:
        raise NotImplementedError


class EmbeddingProvider(ABC):
    @abstractmethod
    def embed_text(self, text: str) -> list[float]:
        raise NotImplementedError


class FileStorageProvider(ABC):
    @abstractmethod
    def save(self, file_name: str, content: bytes) -> str:
        raise NotImplementedError

    @abstractmethod
    def get_path(self, storage_key: str) -> str:
        raise NotImplementedError
