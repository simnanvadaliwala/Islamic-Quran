"""Core public routes for Phase 2: Home, About, Contact, Language & Theme."""

from __future__ import annotations

from flask import (
    Blueprint,
    current_app,
    flash,
    jsonify,
    redirect,
    render_template,
    request,
    session,
    url_for,
)

from services.i18n import translate
from services.security import is_safe_redirect_url, is_valid_email

main_bp = Blueprint("main", __name__)


@main_bp.route("/")
def home():
    """Render the responsive homepage."""
    return render_template("index.html")


@main_bp.route("/about")
def about():
    """Render About Us & source attribution page."""
    return render_template("about.html")


@main_bp.route("/contact", methods=["GET", "POST"])
def contact():
    """Render and validate Contact Us form with CSRF protection."""
    form_data: dict[str, str] = {}

    if request.method == "POST":
        name = request.form.get("name", "").strip()
        email = request.form.get("email", "").strip()
        subject = request.form.get("subject", "").strip()
        message = request.form.get("message", "").strip()
        form_data = {"name": name, "email": email, "subject": subject, "message": message}

        if not (name and email and subject and message):
            flash(translate("contact.error_missing"), "danger")
        elif not is_valid_email(email):
            flash(translate("contact.error_email"), "danger")
        elif not (10 <= len(message) <= 2000):
            flash(translate("contact.error_length"), "danger")
        else:
            # Phase 3 will persist contact inquiries safely in MongoDB if desired.
            current_app.logger.info(
                "Validated contact submission received (subject=%r, length=%d)",
                subject[:80],
                len(message),
            )
            flash(translate("contact.success_msg"), "success")
            return redirect(url_for("main.contact"))

    return render_template("contact.html", form_data=form_data)


@main_bp.route("/set-language/<lang_code>")
def set_language(lang_code: str):
    """Switch active UI language (en, ar, hi) and redirect back safely."""
    supported = current_app.config.get("SUPPORTED_LANGUAGES", ("en", "ar", "hi"))
    if lang_code in supported:
        session["lang"] = lang_code

    next_url = request.args.get("next")
    if is_safe_redirect_url(next_url):
        return redirect(next_url)
    return redirect(url_for("main.home"))


@main_bp.route("/set-theme", methods=["POST"])
def set_theme():
    """Persist user's light/dark mode preference in session."""
    payload = request.get_json(silent=True) or {}
    theme = str(payload.get("theme") or request.form.get("theme", "")).strip().lower()
    supported = current_app.config.get("SUPPORTED_THEMES", ("light", "dark"))

    if theme not in supported:
        return jsonify({"ok": False, "error": "Unsupported theme"}), 400

    session["theme"] = theme
    return jsonify({"ok": True, "theme": theme})
