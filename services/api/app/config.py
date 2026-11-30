from pathlib import Path
from pydantic_settings import BaseSettings, SettingsConfigDict

API_DIR = Path(__file__).resolve().parents[1]


class Settings(BaseSettings):
    database_url: str = "postgresql+asyncpg://USER:PASSWORD@localhost:5432/insurance_onboarding"
    app_env: str = "development"
    api_base_url: str = "http://localhost:8000"
    web_origin: str = "http://localhost:3000"
    auth_secret: str = "development-only-change-this-secret"
    auth_token_ttl_minutes: int = 720
    connection_ticket_ttl_seconds: int = 60
    llm_base_url: str = ""
    llm_api_key: str = ""
    llm_model: str = ""
    llm_timeout_seconds: float = 30
    model_config = SettingsConfigDict(
        env_file=API_DIR / ".env",
        env_file_encoding="utf-8",
        extra="ignore",
        env_ignore_empty=True,
    )


settings = Settings()
