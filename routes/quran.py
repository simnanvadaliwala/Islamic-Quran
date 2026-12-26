"""Quran module routes: 30 Paras (Juz) directory in ascending order and PDF reader."""

from __future__ import annotations

from pathlib import Path

from flask import Blueprint, abort, current_app, render_template, send_file

from services.quran_data import find_para_pdf, get_all_paras, get_para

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
    """Open the Quran PDF Reader page for a specific Para (1–30)."""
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


@quran_bp.route("/para/<int:para_num>/pdf")
def serve_para_pdf(para_num: int):
    """Stream the verified Para PDF inline for viewing or downloading."""
    base_dir = Path(current_app.config["BASE_DIR"])
    pdf_path = find_para_pdf(base_dir, para_num)
    if pdf_path is None:
        abort(404)

    return send_file(
        pdf_path,
        mimetype="application/pdf",
        as_attachment=False,
        download_name=pdf_path.name,
    )
