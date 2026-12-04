"""Environment-backed settings. Secrets stay in the environment."""

from functools import lru_cache
from typing import Literal

from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    """Runtime configuration.

    See `.env.example` and `specs/product.md` safety rules.
    """

    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
        extra="ignore",
    )

    llm_provider: Literal["openai", "gemini"] = "openai"
    openai_api_key: str | None = None
    openai_model: str = "gpt-4o-mini"
    google_api_key: str | None = None
    gemini_model: str = "gemini-2.0-flash"
    redis_url: str | None = None
    chroma_path: str | None = None
    agent_max_steps: int = 8
    agent_max_revisions: int = 2
    rag_top_k: int = 4

    def llm_key_configured(self) -> bool:
        if self.llm_provider == "gemini":
            return bool(self.google_api_key)
        return bool(self.openai_api_key)


@lru_cache
def get_settings() -> Settings:
    return Settings()
