from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    model_config = SettingsConfigDict(env_file=".env", env_file_encoding="utf-8", extra="ignore")

    app_name: str = "Контроль качества звонков"
    app_env: str = "development"
    app_host: str = "0.0.0.0"
    app_port: int = 8000

    database_url: str = "postgresql+psycopg://app:app@postgres:5432/callqa"
    redis_url: str = "redis://redis:6379/0"

    jwt_secret_key: str = "change-me"
    jwt_algorithm: str = "HS256"
    access_token_expire_minutes: int = 30
    refresh_token_expire_minutes: int = 60 * 24 * 7

    storage_path: str = "/app/storage"
    demo_mode: bool = True
    confidence_threshold_manual_review: float = 0.72

    llm_provider: str = "mock"
    stt_provider: str = "mock"
    embedding_provider: str = "mock"
    diarization_provider: str = "mock"


settings = Settings()
