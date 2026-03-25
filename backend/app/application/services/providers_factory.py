from app.application.providers.mock_providers import (
    LocalFileStorageProvider,
    MockDiarizationProvider,
    MockEmbeddingProvider,
    MockLLMAnalysisProvider,
    MockSpeechToTextProvider,
)
from app.application.providers.interfaces import (
    DiarizationProvider,
    EmbeddingProvider,
    FileStorageProvider,
    LLMAnalysisProvider,
    SpeechToTextProvider,
)


class ProvidersFactory:
    @staticmethod
    def speech_to_text() -> SpeechToTextProvider:
        return MockSpeechToTextProvider()

    @staticmethod
    def diarization() -> DiarizationProvider:
        return MockDiarizationProvider()

    @staticmethod
    def llm_analysis() -> LLMAnalysisProvider:
        return MockLLMAnalysisProvider()

    @staticmethod
    def embedding() -> EmbeddingProvider:
        return MockEmbeddingProvider()

    @staticmethod
    def storage() -> FileStorageProvider:
        return LocalFileStorageProvider()
