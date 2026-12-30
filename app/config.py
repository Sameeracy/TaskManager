from pathlib import Path
import os
import secrets

BASE_DIR = Path(__file__).resolve().parent.parent
DEFAULT_DATA_DIR = BASE_DIR / "data"
DEFAULT_DB_PATH = DEFAULT_DATA_DIR / "taskflow.db"


def _default_sqlite_uri() -> str:
    """Build a cross-platform SQLite URI pointing to persistent data storage."""
    return f"sqlite:///{DEFAULT_DB_PATH.as_posix()}"


def _normalize_database_url(url: str | None) -> str:
    if not url or not url.strip():
        return _default_sqlite_uri()
    return url.strip()


class BaseConfig:
    """Shared application configuration."""

    APP_NAME = "TaskFlow"
    APP_VERSION = "1.0.0"

    SECRET_KEY = os.environ.get("SECRET_KEY") or secrets.token_hex(32)
    SECRET_KEY_FROM_ENV = bool(os.environ.get("SECRET_KEY"))

    SQLALCHEMY_DATABASE_URI = _normalize_database_url(os.environ.get("DATABASE_URL"))
    SQLALCHEMY_TRACK_MODIFICATIONS = False
    SQLALCHEMY_ENGINE_OPTIONS = {
        "pool_pre_ping": True,
    }

    TASKS_PER_PAGE = 50
    DEBUG = False
    TESTING = False


class DevelopmentConfig(BaseConfig):
    """Local development configuration."""

    DEBUG = True


class ProductionConfig(BaseConfig):
    """Production configuration for Gunicorn / Docker / cloud deployment."""

    DEBUG = False
    SESSION_COOKIE_HTTPONLY = True
    SESSION_COOKIE_SAMESITE = "Lax"


class TestingConfig(BaseConfig):
    """Isolated testing configuration using an in-memory SQLite database."""

    TESTING = True
    DEBUG = False
    SECRET_KEY = "test-secret-key"
    SECRET_KEY_FROM_ENV = True
    SQLALCHEMY_DATABASE_URI = "sqlite:///:memory:"


CONFIG_MAP = {
    "development": DevelopmentConfig,
    "dev": DevelopmentConfig,
    "production": ProductionConfig,
    "prod": ProductionConfig,
    "testing": TestingConfig,
    "test": TestingConfig,
}


def get_config_class(env_name: str | None = None):
    """Resolve configuration class from FLASK_ENV without deprecated Flask APIs."""
    selected = (env_name or os.environ.get("FLASK_ENV") or "production").strip().lower()
    return CONFIG_MAP.get(selected, ProductionConfig)
