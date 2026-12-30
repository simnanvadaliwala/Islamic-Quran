"""Flask entry point for Quran & Hadith – Islamic Knowledge Portal."""

from __future__ import annotations

from datetime import datetime, timezone
from urllib.parse import quote

from flask import Flask, abort, render_template, request

from config import get_config
from routes.main import main_bp
from routes.namaz import namaz_bp
from routes.prayer import prayer_bp
from routes.quran import quran_bp
from services.i18n import (
    LANGUAGE_META,
    get_current_language,
    get_current_theme,
    get_text_direction,
    translate,
)
from services.security import get_csrf_token, validate_csrf_token


def create_app(config_class=None) -> Flask:
    """Create and configure the Flask application instance."""
    app = Flask(__name__)
    app.config.from_object(config_class or get_config())

    # Register blueprints (Phase 3–7 blueprints will be registered here)
    app.register_blueprint(main_bp)
    app.register_blueprint(quran_bp)
    app.register_blueprint(prayer_bp)
    app.register_blueprint(namaz_bp)

    # Inject shared template helpers & i18n context
    @app.context_processor
    def inject_globals():
        lang = get_current_language()
        wa_digits = "".join(ch for ch in str(app.config.get("CONTACT_WHATSAPP_NUMBER", "")) if ch.isdigit())
        wa_text = quote("Assalamu Alaikum Simnan I. Vadaliwala, I am contacting you from the Quran & Hadith Portal.")
        whatsapp_url = f"https://wa.me/{wa_digits}?text={wa_text}" if wa_digits else "#"
        return {
            "t": translate,
            "current_lang": lang,
            "text_dir": get_text_direction(lang),
            "current_theme": get_current_theme(),
            "languages": LANGUAGE_META,
            "csrf_token": get_csrf_token,
            "current_year": datetime.now(timezone.utc).year,
            "contact_name": app.config.get("CONTACT_NAME", "Simnan I. Vadaliwala"),
            "contact_phone_display": app.config.get("CONTACT_PHONE_DISPLAY", "8511743200"),
            "whatsapp_url": whatsapp_url,
        }

    # CSRF protection for all state-changing requests
    @app.before_request
    def enforce_csrf():
        if request.method in {"POST", "PUT", "PATCH", "DELETE"}:
            if not validate_csrf_token():
                abort(403, description="Invalid or missing CSRF token.")

    # Safe security headers on all responses
    @app.after_request
    def apply_security_headers(response):
        response.headers.setdefault("X-Content-Type-Options", "nosniff")
        response.headers.setdefault("X-Frame-Options", "SAMEORIGIN")
        response.headers.setdefault("Referrer-Policy", "strict-origin-when-cross-origin")
        return response

    # Clean error handlers (never expose internal stack traces)
    @app.errorhandler(403)
    def forbidden(_error):
        return render_template("errors/403.html"), 403

    @app.errorhandler(404)
    def not_found(_error):
        return render_template("errors/404.html"), 404

    @app.errorhandler(500)
    def internal_error(_error):
        return render_template("errors/500.html"), 500

    return app


app = create_app()

if __name__ == "__main__":
    app.run(host="127.0.0.1", port=5000, debug=app.config.get("DEBUG", True))
