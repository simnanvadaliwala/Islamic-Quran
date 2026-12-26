"""Application configuration loaded from environment variables."""

import os
import secrets
from datetime import timedelta
from pathlib import Path

from dotenv import load_dotenv

BASE_DIR = Path(__file__).resolve().parent
load_dotenv(BASE_DIR / ".env")


def _parse_bool(value: str | None, default: bool = False) -> bool:
    if value is None:
        return default
    return value.strip().lower() in {"1", "true", "yes", "on"}


class Config:
    """Base configuration shared across environments."""

    BASE_DIR = BASE_DIR
    SITE_NAME = os.getenv("SITE_NAME", "Quran & Hadith – Islamic Knowledge Portal")
    SECRET_KEY = os.getenv("SECRET_KEY") or secrets.token_hex(32)

    # Session & Cookie Security
    SESSION_COOKIE_HTTPONLY = True
    SESSION_COOKIE_SAMESITE = "Lax"
    SESSION_COOKIE_SECURE = _parse_bool(os.getenv("SESSION_COOKIE_SECURE"), False)
    PERMANENT_SESSION_LIFETIME = timedelta(days=7)

    # MongoDB Atlas Settings (connected in Phase 3)
    MONGODB_URI = os.getenv("MONGODB_URI", "")
    MONGODB_DB_NAME = os.getenv("MONGODB_DB_NAME", "islamic_knowledge_db")

    # Localization & Theme
    SUPPORTED_LANGUAGES = ("en", "ar", "hi")
    RTL_LANGUAGES = ("ar",)
    DEFAULT_LANG = os.getenv("DEFAULT_LANG", "en")
    SUPPORTED_THEMES = ("light", "dark")
    DEFAULT_THEME = os.getenv("DEFAULT_THEME", "light")

    # Contact info
    CONTACT_NAME = os.getenv("CONTACT_NAME", "Simnan I. Vadaliwala")
    CONTACT_PHONE_DISPLAY = os.getenv("CONTACT_PHONE_DISPLAY", "8511743200")
    CONTACT_WHATSAPP_NUMBER = os.getenv("CONTACT_WHATSAPP_NUMBER", "918511743200")
    CONTACT_EMAIL = os.getenv("CONTACT_EMAIL", "support@example.com")

    # Protection against oversized form requests
    MAX_CONTENT_LENGTH = 2 * 1024 * 1024  # 2 MB

    # Security flags
    WTF_CSRF_ENABLED = True


class DevelopmentConfig(Config):
    """Local development settings."""

    DEBUG = True
    TESTING = False


class ProductionConfig(Config):
    """Production settings (Render)."""

    DEBUG = False
    TESTING = False
    SESSION_COOKIE_SECURE = _parse_bool(os.getenv("SESSION_COOKIE_SECURE"), True)


class TestingConfig(Config):
    """Automated testing settings."""

    DEBUG = False
    TESTING = True
    WTF_CSRF_ENABLED = False


CONFIG_MAP = {
    "development": DevelopmentConfig,
    "production": ProductionConfig,
    "testing": TestingConfig,
}


def get_config():
    """Return the active config class based on FLASK_ENV."""
    env = os.getenv("FLASK_ENV", "development").strip().lower()
    return CONFIG_MAP.get(env, DevelopmentConfig)
