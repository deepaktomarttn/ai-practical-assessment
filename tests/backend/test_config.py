import pytest

from app.core.config import Settings, get_settings
from app.core.paths import PROJECT_ROOT


@pytest.fixture(autouse=True)
def clear_settings_cache():
    get_settings.cache_clear()
    yield
    get_settings.cache_clear()


def test_default_settings():
    settings = Settings()

    assert settings.app_name == "Support Ticket Management System"
    assert settings.app_env == "development"
    assert settings.debug is True
    assert settings.api_v1_prefix == "/api/v1"
    assert settings.database_echo is False
    assert settings.is_sqlite is True


def test_resolved_database_url_uses_project_root():
    settings = Settings(_env_file=None, database_url="sqlite:///database/app.db")

    expected_path = (PROJECT_ROOT / "database" / "app.db").resolve()
    assert settings.resolved_database_url == f"sqlite:///{expected_path}"


def test_cors_origins_list_parses_comma_separated_values():
    settings = Settings(
        _env_file=None,
        cors_origins="http://localhost:5173, http://127.0.0.1:5173 ,http://example.com",
    )

    assert settings.cors_origins_list == [
        "http://localhost:5173",
        "http://127.0.0.1:5173",
        "http://example.com",
    ]


def test_settings_load_from_environment(monkeypatch):
    monkeypatch.setenv("APP_ENV", "testing")
    monkeypatch.setenv("DEBUG", "false")
    monkeypatch.setenv("DATABASE_ECHO", "true")
    monkeypatch.setenv("API_V1_PREFIX", "/api/test")

    settings = Settings(_env_file=None)

    assert settings.app_env == "testing"
    assert settings.debug is False
    assert settings.database_echo is True
    assert settings.api_v1_prefix == "/api/test"
    assert settings.is_testing is True


def test_ensure_database_directory_creates_parent(tmp_path, monkeypatch):
    db_file = tmp_path / "nested" / "test.db"
    monkeypatch.setenv("DATABASE_URL", f"sqlite:///{db_file}")

    settings = Settings(_env_file=None)

    settings.ensure_database_directory()

    assert db_file.parent.exists()


def test_get_settings_is_cached():
    first = get_settings()
    second = get_settings()

    assert first is second


def test_sqlite_memory_database_does_not_require_directory():
    settings = Settings(_env_file=None, database_url="sqlite:///:memory:")

    settings.ensure_database_directory()

    assert settings.resolved_database_url == "sqlite:///:memory:"
