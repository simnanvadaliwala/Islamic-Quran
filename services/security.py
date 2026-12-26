"""Lightweight CSRF protection and input helpers compatible with Flask 3.

In Phase 6 (Authentication), Flask-WTF and Flask-Bcrypt will be wired alongside
user registration/login forms. This module ensures every POST request in Phase 2
(Contact form, theme/language switches) is protected by a constant-time verified
per-session CSRF token with zero external failures.
"""

from __future__ import annotations

import hmac
import re
import secrets
from urllib.parse import urlparse

from flask import current_app, request, session

EMAIL_PATTERN = re.compile(r"^[^@\s]+@[^@\s]+\.[^@\s]+$")


def get_csrf_token() -> str:
    """Return the current session's CSRF token, generating one if missing."""
    token = session.get("_csrf_token")
    if not isinstance(token, str) or len(token) < 32:
        token = secrets.token_urlsafe(32)
        session["_csrf_token"] = token
    return token


def validate_csrf_token() -> bool:
    """Validate CSRF token submitted via form field or request header."""
    if not current_app.config.get("WTF_CSRF_ENABLED", True):
        return True
    expected = session.get("_csrf_token")
    if not expected:
        return False
    provided = (
        request.form.get("csrf_token")
        or request.headers.get("X-CSRFToken")
        or request.headers.get("X-CSRF-Token")
    )
    if not provided and request.is_json:
        payload = request.get_json(silent=True) or {}
        if isinstance(payload, dict):
            provided = payload.get("csrf_token")
    if not isinstance(provided, str):
        return False
    return hmac.compare_digest(expected, provided)


def is_safe_redirect_url(target: str | None) -> bool:
    """Allow only same-origin relative redirects to prevent open-redirect bugs."""
    if not target:
        return False
    parsed = urlparse(target)
    if parsed.scheme or parsed.netloc:
        return False
    return target.startswith("/") and not target.startswith("//")


def is_valid_email(email: str) -> bool:
    """Perform basic syntactic email validation."""
    return bool(email and len(email) <= 254 and EMAIL_PATTERN.match(email))
