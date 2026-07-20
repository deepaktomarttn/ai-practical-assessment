from functools import lru_cache
from pathlib import Path
from typing import Literal

from pydantic import Field, computed_field, field_validator
from pydantic_settings import BaseSettings, SettingsConfigDict

from app.core.paths import BACKEND_DIR, DEFAULT_DATABASE_PATH, PROJECT_ROOT

AppEnvironment = Literal["development", "testing", "production"]


class Settings(BaseSettings):
    """Centralized application configuration loaded from environment variables."""

    model_config = SettingsConfigDict(
        env_file=BACKEND_DIR / ".env",
        env_file_encoding="utf-8",
        case_sensitive=False,
        extra="ignore",
        populate_by_name=True,
    )

    # Application
    app_name: str = Field(
        default="Support Ticket Management System",
        alias="APP_NAME",
    )
    app_env: AppEnvironment = Field(default="development", alias="APP_ENV")
    debug: bool = Field(default=True, alias="DEBUG")

    # API
    api_v1_prefix: str = Field(default="/api/v1", alias="API_V1_PREFIX")

    # Database
    database_url: str = Field(
        default=f"sqlite:///{DEFAULT_DATABASE_PATH}",
        alias="DATABASE_URL",
    )
    database_echo: bool = Field(default=False, alias="DATABASE_ECHO")

    # CORS
    cors_origins: str = Field(
        default="http://localhost:5173,http://127.0.0.1:5173",
        alias="CORS_ORIGINS",
    )

    @field_validator("app_env", mode="before")
    @classmethod
    def normalize_app_env(cls, value: str) -> str:
        return value.lower().strip()

    @computed_field
    @property
    def is_development(self) -> bool:
        return self.app_env == "development"

    @computed_field
    @property
    def is_testing(self) -> bool:
        return self.app_env == "testing"

    @computed_field
    @property
    def is_production(self) -> bool:
        return self.app_env == "production"

    @computed_field
    @property
    def cors_origins_list(self) -> list[str]:
        return [origin.strip() for origin in self.cors_origins.split(",") if origin.strip()]

    @computed_field
    @property
    def resolved_database_url(self) -> str:
        """Return the database URL with relative SQLite paths resolved to absolute paths."""
        url = self.database_url
        sqlite_prefix = "sqlite:///"

        if not url.startswith(sqlite_prefix):
            return url

        db_path = url[len(sqlite_prefix) :]

        if db_path == ":memory:":
            return url

        path = Path(db_path)
        if path.is_absolute():
            return url

        resolved = (PROJECT_ROOT / path).resolve()
        return f"{sqlite_prefix}{resolved}"

    @computed_field
    @property
    def is_sqlite(self) -> bool:
        return self.resolved_database_url.startswith("sqlite")

    @computed_field
    @property
    def sqlite_connect_args(self) -> dict[str, bool]:
        return {"check_same_thread": False}

    def ensure_database_directory(self) -> None:
        """Create the parent directory for a file-based SQLite database."""
        if not self.is_sqlite:
            return

        url = self.resolved_database_url
        if url.endswith(":memory:") or url.endswith("/:memory:"):
            return

        db_path = url.replace("sqlite:///", "", 1)
        Path(db_path).parent.mkdir(parents=True, exist_ok=True)


@lru_cache
def get_settings() -> Settings:
    return Settings()


settings = get_settings()
