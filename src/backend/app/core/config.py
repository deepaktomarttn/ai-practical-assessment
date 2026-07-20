from functools import lru_cache
from pathlib import Path

from pydantic import Field
from pydantic_settings import BaseSettings, SettingsConfigDict

BACKEND_DIR = Path(__file__).resolve().parents[2]
PROJECT_ROOT = BACKEND_DIR.parent.parent


class Settings(BaseSettings):
    model_config = SettingsConfigDict(
        env_file=BACKEND_DIR / ".env",
        env_file_encoding="utf-8",
        case_sensitive=False,
        extra="ignore",
    )

    app_env: str = Field(default="development", alias="APP_ENV")
    debug: bool = Field(default=True, alias="DEBUG")
    api_v1_prefix: str = Field(default="/api/v1", alias="API_V1_PREFIX")
    database_url: str = Field(
        default=f"sqlite:///{PROJECT_ROOT / 'database' / 'app.db'}",
        alias="DATABASE_URL",
    )
    cors_origins: str = Field(
        default="http://localhost:5173,http://127.0.0.1:5173",
        alias="CORS_ORIGINS",
    )

    @property
    def cors_origins_list(self) -> list[str]:
        return [origin.strip() for origin in self.cors_origins.split(",") if origin.strip()]

    def resolve_database_url(self) -> str:
        """Resolve sqlite relative paths against the project root."""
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


@lru_cache
def get_settings() -> Settings:
    return Settings()


settings = get_settings()
