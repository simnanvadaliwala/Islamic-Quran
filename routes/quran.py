"""Quran module routes: 30 Paras (Juz) directory, direct Mushaf reader, and audio."""

from __future__ import annotations

from pathlib import Path

from flask import Blueprint, abort, current_app, render_template, send_file

from services.quran_data import get_all_paras, get_para, has_featured_surah55_audio

quran_bp = Blueprint("quran", __name__, url_prefix="/quran")


@quran_bp.route("/")
def index():
    """Display all 30 Paras (01 to 30) in ascending order with featured audio."""
    base_dir = Path(current_app.config["BASE_DIR"])
    paras = get_all_paras(base_dir)
    available_count = sum(1 for item in paras if item["available"])
    has_surah55 = has_featured_surah55_audio(base_dir)
    return render_template(
        "quran.html",
        paras=paras,
        available_count=available_count,
        has_surah55=has_surah55,
    )


@quran_bp.route("/para/<int:para_num>")
def view_para(para_num: int):
    """Open the direct Quran reader page with pages inline and Play/Pause audio."""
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


@quran_bp.route("/audio/ar-rahman")
def serve_featured_audio():
    """Stream the uploaded Surah Ar-Rahman (055.mp3) recitation with seeking support."""
    base_dir = Path(current_app.config["BASE_DIR"])
    audio_path = base_dir / "055.mp3"
    if not audio_path.is_file():
        abort(404)
    return send_file(audio_path, mimetype="audio/mpeg", conditional=True)
