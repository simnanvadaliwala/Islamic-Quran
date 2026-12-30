"""Routes for the Namaz Guide (5-Times Rakat table & Duas with Hindi/Gujarati tarjuma)."""

from __future__ import annotations

from flask import Blueprint, render_template

from services.namaz_data import NAMAZ_RECITATIONS, RAKAT_TABLE

namaz_bp = Blueprint("namaz", __name__, url_prefix="/namaz")


@namaz_bp.route("/")
def index():
    """Render the Namaz Guide with Rakat table and essential recitations."""
    return render_template(
        "namaz.html",
        rakat_table=RAKAT_TABLE,
        recitations=NAMAZ_RECITATIONS,
    )
