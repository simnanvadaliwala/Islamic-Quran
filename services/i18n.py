"""Internationalization helper for Arabic (RTL), English (LTR), and Hindi (LTR)."""

from __future__ import annotations

import json
from functools import lru_cache
from pathlib import Path
from typing import Any

from flask import current_app, session

TRANSLATIONS_DIR = Path(__file__).resolve().parent.parent / "translations"

LANGUAGE_META: dict[str, dict[str, str]] = {
    "en": {"code": "en", "label": "English", "native": "English", "dir": "ltr"},
    "ar": {"code": "ar", "label": "Arabic", "native": "العربية", "dir": "rtl"},
    "hi": {"code": "hi", "label": "Hindi", "native": "हिन्दी", "dir": "ltr"},
}


@lru_cache(maxsize=8)
def _load_locale(lang_code: str) -> dict[str, Any]:
    path = TRANSLATIONS_DIR / f"{lang_code}.json"
    if not path.exists():
        return {}
    with path.open("r", encoding="utf-8") as handle:
        return json.load(handle)


def get_current_language() -> str:
    """Return validated active language code from session or config default."""
    supported = current_app.config.get("SUPPORTED_LANGUAGES", ("en", "ar", "hi"))
    default = current_app.config.get("DEFAULT_LANG", "en")
    lang = session.get("lang", default)
    return lang if lang in supported else default


def get_text_direction(lang_code: str | None = None) -> str:
    """Return 'rtl' for Arabic and 'ltr' for English/Hindi."""
    code = lang_code or get_current_language()
    rtl_langs = current_app.config.get("RTL_LANGUAGES", ("ar",))
    return "rtl" if code in rtl_langs else "ltr"


def get_current_theme() -> str:
    """Return validated active theme ('light' or 'dark')."""
    supported = current_app.config.get("SUPPORTED_THEMES", ("light", "dark"))
    default = current_app.config.get("DEFAULT_THEME", "light")
    theme = session.get("theme", default)
    return theme if theme in supported else default


def translate(key: str, default: str | None = None) -> str:
    """Resolve a dotted translation key (e.g. 'nav.home') with English fallback."""
    lang = get_current_language()
    value = _lookup(_load_locale(lang), key)
    if value is None and lang != "en":
        value = _lookup(_load_locale("en"), key)
    if value is None:
        return default if default is not None else key
    return str(value)


def _lookup(data: dict[str, Any], key: str) -> Any:
    current: Any = data
    for part in key.split("."):
        if not isinstance(current, dict) or part not in current:
            return None
        current = current[part]
    return current


def clear_translation_cache() -> None:
    """Clear cached locale dictionaries (useful during development)."""
    _load_locale.cache_clear()
