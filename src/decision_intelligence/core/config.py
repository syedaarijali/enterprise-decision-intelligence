from functools import lru_cache

from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    app_env: str = "development"
    database_url: str = "sqlite:///./decision_intelligence.db"
    llm_provider: str = "deterministic"
    openai_api_key: str = ""
    openai_model: str = "gpt-4o-mini"
    max_sql_rows: int = 200
    log_level: str = "INFO"
    api_url: str = "http://localhost:8000"
    model_config = SettingsConfigDict(env_file=".env", extra="ignore")


@lru_cache
def get_settings() -> Settings:
    return Settings()
