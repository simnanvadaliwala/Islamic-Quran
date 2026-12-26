"""Quran module routes: 30 Paras (Juz) directory and direct in-page Mushaf reader."""

from __future__ import annotations

from pathlib import Path

from flask import Blueprint, abort, current_app, render_template

from services.quran_data import get_all_paras, get_para

quran_bp = Blueprint("quran", __name__, url_prefix="/quran")


@quran_bp.route("/")
def index():
    """Display all 30 Paras (01 to 30) in ascending order."""
    base_dir = Path(current_app.config["BASE_DIR"])
    paras = get_all_paras(base_dir)
    available_count = sum(1 for item in paras if item["available"])
    return render_template("quran.html", paras=paras, available_count=available_count)


@quran_bp.route("/para/<int:para_num>")
def view_para(para_num: int):
    """Open the direct Quran reader page showing the Para pages inline (no PDF viewer)."""
    base_dir = Path(current_app.config["BASE_DIR"])
    para = get_para(base_dir, para_num)
    if para is None:
        abort(404)

    prev_para = para_num - 1 if para_num > 1 else None
    next_para = para_num + 1 if para_num < 30 else None
    return render_template(
        "para_reader.html",
        para=para,
        prev_para=prev_para,
        next_para=next_para,
    )
