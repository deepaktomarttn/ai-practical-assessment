"""Application settings loaded from environment variables."""

from functools import lru_cache
from typing import Annotated, Literal

from pydantic import Field, field_validator
from pydantic_settings import BaseSettings, NoDecode, SettingsConfigDict


class Settings(BaseSettings):
    """Runtime configuration for the FastAPI application."""

    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
        extra="ignore",
    )

    app_name: str = Field(default="Support Ticket API", alias="APP_NAME")
    app_env: str = Field(default="development", alias="APP_ENV")
    log_level: str = Field(default="INFO", alias="LOG_LEVEL")
    database_url: str = Field(
        default="sqlite:///./data/tickets.db",
        alias="DATABASE_URL",
    )
    cors_origins: Annotated[list[str], NoDecode] = Field(
        default_factory=lambda: ["http://localhost:5173"],
        alias="CORS_ORIGINS",
    )
    api_v1_prefix: str = Field(default="/api/v1", alias="API_V1_PREFIX")

    # C2 AI assistant
    gemini_api_key: str | None = Field(default=None, alias="GEMINI_API_KEY")
    assistant_llm_mode: Literal["auto", "mock", "gemini"] = Field(
        default="auto",
        alias="ASSISTANT_LLM_MODE",
    )
    assistant_model: str = Field(default="gemini-2.0-flash", alias="ASSISTANT_MODEL")
    assistant_embedding_model: str = Field(
        default="gemini-embedding-001",
        alias="ASSISTANT_EMBEDDING_MODEL",
    )
    assistant_rag_backend: Literal["chroma", "lexical"] = Field(
        default="chroma",
        alias="ASSISTANT_RAG_BACKEND",
    )
    assistant_rag_embedding_mode: Literal["auto", "gemini", "hash"] = Field(
        default="auto",
        alias="ASSISTANT_RAG_EMBEDDING_MODE",
    )
    assistant_rag_lexical_first: bool = Field(
        default=True,
        alias="ASSISTANT_RAG_LEXICAL_FIRST",
    )
    assistant_rag_fast_synthesis: bool = Field(
        default=False,
        alias="ASSISTANT_RAG_FAST_SYNTHESIS",
    )
    assistant_use_mcp: bool = Field(default=True, alias="ASSISTANT_USE_MCP")
    assistant_mcp_persistent: bool = Field(
        default=True,
        alias="ASSISTANT_MCP_PERSISTENT",
    )
    assistant_mcp_inprocess_fallback: bool = Field(
        default=False,
        alias="ASSISTANT_MCP_INPROCESS_FALLBACK",
    )
    assistant_max_history_messages: int = Field(
        default=20,
        alias="ASSISTANT_MAX_HISTORY_MESSAGES",
    )
    assistant_summarize_after_messages: int = Field(
        default=12,
        alias="ASSISTANT_SUMMARIZE_AFTER_MESSAGES",
    )

    @field_validator("cors_origins", mode="before")
    @classmethod
    def parse_cors_origins(cls, value: object) -> object:
        """Accept comma-separated CORS origins from environment strings."""
        if isinstance(value, str):
            return [origin.strip() for origin in value.split(",") if origin.strip()]
        return value

    @field_validator("app_env")
    @classmethod
    def validate_app_env(cls, value: str) -> str:
        """Restrict app environment to known values."""
        allowed = {"development", "production", "test"}
        if value not in allowed:
            msg = f"APP_ENV must be one of {sorted(allowed)}"
            raise ValueError(msg)
        return value


@lru_cache
def get_settings() -> Settings:
    """Return a cached Settings instance."""
    return Settings()


settings = get_settings()
