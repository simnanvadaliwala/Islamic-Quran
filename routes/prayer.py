"""Routes for zone-wise Islamic Prayer Times (Namaz / Salah)."""

from __future__ import annotations

from flask import Blueprint, jsonify, render_template, request

from services.prayer_service import (
    ASR_SCHOOLS,
    CALCULATION_METHODS,
    COMMON_TIMEZONES,
    DEFAULT_PRESET,
    PRESET_BY_ID,
    ZONE_PRESETS,
    fetch_prayer_times_by_city,
    fetch_prayer_times_by_coords,
)

prayer_bp = Blueprint("prayer", __name__, url_prefix="/prayer-times")


def _parse_int(raw: str | None, default: int) -> int:
    try:
        return int(raw) if raw is not None and raw != "" else default
    except (TypeError, ValueError):
        return default


def _resolve_prayer_request():
    preset_id = request.args.get("preset", "").strip().lower()
    lat_raw = request.args.get("lat")
    lon_raw = request.args.get("lon")

    if lat_raw is not None and lon_raw is not None:
        try:
            lat = float(lat_raw)
            lon = float(lon_raw)
        except (TypeError, ValueError):
            return {"ok": False, "error": "Invalid location coordinates."}, {
                "preset": "",
                "city": "",
                "country": "",
                "timezone": request.args.get("tz", "").strip() or DEFAULT_PRESET["timezone"],
                "method": _parse_int(request.args.get("method"), 1),
                "school": _parse_int(request.args.get("school"), 1),
            }
        method = _parse_int(request.args.get("method"), 1)
        school = _parse_int(request.args.get("school"), 1)
        tz = request.args.get("tz", "").strip()
        data = fetch_prayer_times_by_coords(lat, lon, timezone_str=tz or None, method=method, school=school)
        selected = {
            "preset": "",
            "city": "",
            "country": "",
            "timezone": data.get("timezone", tz or "UTC"),
            "method": method,
            "school": school,
        }
        return data, selected

    preset = PRESET_BY_ID.get(preset_id)
    if preset and not request.args.get("city"):
        city = preset["city"]
        country = preset["country"]
        tz = request.args.get("tz", "").strip() or preset["timezone"]
        method = _parse_int(request.args.get("method"), preset["method"])
        school = _parse_int(request.args.get("school"), preset["school"])
        active_preset = preset["id"]
    else:
        city = request.args.get("city", "").strip() or DEFAULT_PRESET["city"]
        country = request.args.get("country", "").strip() or DEFAULT_PRESET["country"]
        tz = request.args.get("tz", "").strip() or DEFAULT_PRESET["timezone"]
        method = _parse_int(request.args.get("method"), DEFAULT_PRESET["method"])
        school = _parse_int(request.args.get("school"), DEFAULT_PRESET["school"])
        active_preset = preset["id"] if preset else (DEFAULT_PRESET["id"] if city == DEFAULT_PRESET["city"] and country == DEFAULT_PRESET["country"] else "")

    data = fetch_prayer_times_by_city(city=city, country=country, timezone_str=tz, method=method, school=school)
    selected = {
        "preset": active_preset,
        "city": city,
        "country": country,
        "timezone": tz,
        "method": method,
        "school": school,
    }
    return data, selected


@prayer_bp.route("/")
def index():
    """Render the zone-wise Prayer Times page."""
    result, selected = _resolve_prayer_request()
    return render_template(
        "prayer_times.html",
        result=result,
        selected=selected,
        presets=ZONE_PRESETS,
        timezones=COMMON_TIMEZONES,
        methods=CALCULATION_METHODS,
        schools=ASR_SCHOOLS,
    )


@prayer_bp.route("/api")
def api():
    """Return zone-wise Prayer Times as JSON for dynamic updates."""
    result, _selected = _resolve_prayer_request()
    status = 200 if result.get("ok") else 502
    return jsonify(result), status
