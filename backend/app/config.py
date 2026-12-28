from functools import lru_cache

from pydantic import Field, field_validator
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    model_config = SettingsConfigDict(env_file='.env', extra='ignore')

    jwt_secret: str = Field(min_length=32)
    database_url: str = 'sqlite:///./case_assistant.db'
    access_token_minutes: int = Field(default=60, ge=1, le=1440)
    cors_origins: str = 'http://localhost:5173,http://127.0.0.1:5173'
    llm_api_key: str = ''
    openai_api_key: str = ''
    llm_model: str = 'gpt-4o-mini'
    embedding_model: str = 'text-embedding-3-small'

    @field_validator('llm_model', 'embedding_model', mode='before')
    @classmethod
    def use_default_for_empty_model(cls, value, info):
        if isinstance(value, str) and not value.strip():
            return 'gpt-4o-mini' if info.field_name == 'llm_model' else 'text-embedding-3-small'
        return value

    @property
    def api_key(self) -> str:
        return self.openai_api_key.strip() or self.llm_api_key.strip()

    @property
    def allowed_origins(self) -> list[str]:
        return [origin.strip() for origin in self.cors_origins.split(',') if origin.strip()]


@lru_cache
def get_settings() -> Settings:
    return Settings()
