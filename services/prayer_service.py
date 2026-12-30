"""Zone-wise Islamic Prayer Times service powered by the verified AlAdhan API.

No API key required. Attribution: https://aladhan.com/prayer-times-api
"""

from __future__ import annotations

import time
from datetime import datetime
from typing import Any
from zoneinfo import ZoneInfo, available_timezones

import requests

ALADHAN_CITY_URL = "https://api.aladhan.com/v1/timingsByCity"
ALADHAN_COORDS_URL = "https://api.aladhan.com/v1/timings"
REQUEST_TIMEOUT_SECONDS = 8
CACHE_TTL_SECONDS = 600  # 10 minutes

# Verified AlAdhan calculation methods
CALCULATION_METHODS: list[dict[str, Any]] = [
    {"id": 1, "name": "University of Islamic Sciences, Karachi (South Asia)"},
    {"id": 2, "name": "Islamic Society of North America (ISNA)"},
    {"id": 3, "name": "Muslim World League (MWL)"},
    {"id": 4, "name": "Umm Al-Qura University, Makkah"},
    {"id": 5, "name": "Egyptian General Authority of Survey"},
    {"id": 13, "name": "Diyanet İşleri Başkanlığı (Turkey)"},
]
VALID_METHOD_IDS = {m["id"] for m in CALCULATION_METHODS}

# Verified AlAdhan Asr juristic schools
ASR_SCHOOLS: list[dict[str, Any]] = [
    {"id": 1, "name_en": "Hanafi", "name_ar": "حنفي", "name_hi": "हनफ़ी"},
    {"id": 0, "name_en": "Shafi / Standard", "name_ar": "شافعي / قياسي", "name_hi": "शाफ़ई / मानक"},
]
VALID_SCHOOL_IDS = {s["id"] for s in ASR_SCHOOLS}

# Curated zone-wise city presets
ZONE_PRESETS: list[dict[str, Any]] = [
    {"id": "ahmedabad", "label": "Ahmedabad, India (IST)", "city": "Ahmedabad", "country": "India", "timezone": "Asia/Kolkata", "method": 1, "school": 1},
    {"id": "mumbai", "label": "Mumbai, India (IST)", "city": "Mumbai", "country": "India", "timezone": "Asia/Kolkata", "method": 1, "school": 1},
    {"id": "surat", "label": "Surat, India (IST)", "city": "Surat", "country": "India", "timezone": "Asia/Kolkata", "method": 1, "school": 1},
    {"id": "delhi", "label": "New Delhi, India (IST)", "city": "New Delhi", "country": "India", "timezone": "Asia/Kolkata", "method": 1, "school": 1},
    {"id": "hyderabad", "label": "Hyderabad, India (IST)", "city": "Hyderabad", "country": "India", "timezone": "Asia/Kolkata", "method": 1, "school": 1},
    {"id": "makkah", "label": "Makkah, Saudi Arabia (AST)", "city": "Makkah", "country": "Saudi Arabia", "timezone": "Asia/Riyadh", "method": 4, "school": 0},
    {"id": "madinah", "label": "Madinah, Saudi Arabia (AST)", "city": "Madinah", "country": "Saudi Arabia", "timezone": "Asia/Riyadh", "method": 4, "school": 0},
    {"id": "dubai", "label": "Dubai, UAE (GST)", "city": "Dubai", "country": "United Arab Emirates", "timezone": "Asia/Dubai", "method": 3, "school": 0},
    {"id": "karachi", "label": "Karachi, Pakistan (PKT)", "city": "Karachi", "country": "Pakistan", "timezone": "Asia/Karachi", "method": 1, "school": 1},
    {"id": "dhaka", "label": "Dhaka, Bangladesh (BST)", "city": "Dhaka", "country": "Bangladesh", "timezone": "Asia/Dhaka", "method": 1, "school": 1},
    {"id": "london", "label": "London, UK (GMT/BST)", "city": "London", "country": "United Kingdom", "timezone": "Europe/London", "method": 3, "school": 0},
    {"id": "istanbul", "label": "Istanbul, Turkey (TRT)", "city": "Istanbul", "country": "Turkey", "timezone": "Europe/Istanbul", "method": 13, "school": 1},
    {"id": "cairo", "label": "Cairo, Egypt (EET)", "city": "Cairo", "country": "Egypt", "timezone": "Africa/Cairo", "method": 5, "school": 0},
    {"id": "kuala_lumpur", "label": "Kuala Lumpur, Malaysia (MYT)", "city": "Kuala Lumpur", "country": "Malaysia", "timezone": "Asia/Kuala_Lumpur", "method": 3, "school": 0},
    {"id": "new_york", "label": "New York, USA (EST/EDT)", "city": "New York", "country": "United States", "timezone": "America/New_York", "method": 2, "school": 0},
    {"id": "chicago", "label": "Chicago, USA (CST/CDT)", "city": "Chicago", "country": "United States", "timezone": "America/Chicago", "method": 2, "school": 0},
]
PRESET_BY_ID = {item["id"]: item for item in ZONE_PRESETS}
DEFAULT_PRESET = ZONE_PRESETS[0]

# Common IANA time zones shown in the dropdown
COMMON_TIMEZONES: list[str] = [
    "Asia/Kolkata",
    "Asia/Karachi",
    "Asia/Dhaka",
    "Asia/Riyadh",
    "Asia/Dubai",
    "Asia/Kuwait",
    "Asia/Qatar",
    "Asia/Kuala_Lumpur",
    "Asia/Singapore",
    "Asia/Jakarta",
    "Europe/London",
    "Europe/Paris",
    "Europe/Berlin",
    "Europe/Istanbul",
    "Africa/Cairo",
    "Africa/Johannesburg",
    "America/New_York",
    "America/Chicago",
    "America/Denver",
    "America/Los_Angeles",
    "America/Toronto",
    "Australia/Sydney",
    "UTC",
]

PRAYER_META: list[dict[str, str]] = [
    {"key": "Fajr", "ar": "الفجر", "en": "Fajr", "hi": "फ़ज्र", "icon": "bi-sunrise"},
    {"key": "Sunrise", "ar": "الشروق", "en": "Sunrise", "hi": "सूर्योदय", "icon": "bi-sun"},
    {"key": "Dhuhr", "ar": "الظهر", "en": "Dhuhr", "hi": "ज़ुहर", "icon": "bi-brightness-high"},
    {"key": "Asr", "ar": "العصر", "en": "Asr", "hi": "अस्र", "icon": "bi-cloud-sun"},
    {"key": "Maghrib", "ar": "المغرب", "en": "Maghrib", "hi": "मग़रिब", "icon": "bi-sunset"},
    {"key": "Isha", "ar": "العشاء", "en": "Isha", "hi": "इशा", "icon": "bi-moon-stars"},
]

try:
    _KNOWN_TIMEZONES = set(available_timezones())
except Exception:
    _KNOWN_TIMEZONES = set(COMMON_TIMEZONES)
_CACHE: dict[tuple, tuple[float, dict[str, Any]]] = {}


def is_valid_timezone(tz_name: str | None) -> bool:
    """Validate an IANA timezone string."""
    if not tz_name:
        return False
    if tz_name in COMMON_TIMEZONES or tz_name in _KNOWN_TIMEZONES:
        return True
    try:
        ZoneInfo(tz_name)
        return True
    except Exception:
        return False


def _clean_time(raw: str) -> str:
    """Extract HH:MM from AlAdhan values such as '05:18 (IST)'."""
    return str(raw or "").split(" ")[0].strip()[:5]


def _format_12h(hhmm: str) -> str:
    """Convert 24-hour HH:MM into 12-hour format like '5:18 AM'."""
    try:
        dt = datetime.strptime(hhmm, "%H:%M")
        return dt.strftime("%I:%M %p").lstrip("0")
    except ValueError:
        return hhmm


def compute_next_prayer(prayers: list[dict[str, str]], tz_name: str) -> dict[str, Any] | None:
    """Compute the upcoming obligatory Salah and remaining time (Next Prayer - Current Time)."""
    try:
        now = datetime.now(ZoneInfo(tz_name))
    except Exception:
        now = datetime.utcnow()
    now_sec = now.hour * 3600 + now.minute * 60 + now.second

    salah_items = [p for p in prayers if p.get("key") != "Sunrise" and ":" in p.get("time_24", "")]
    best: dict[str, Any] | None = None
    best_diff = 10**9
    current_prayer: dict[str, str] | None = None
    last_passed_sec = -1

    for item in salah_items:
        try:
            hh, mm = [int(p) for p in item["time_24"].split(":")[:2]]
        except ValueError:
            continue
        p_sec = hh * 3600 + mm * 60
        if p_sec <= now_sec and p_sec > last_passed_sec:
            last_passed_sec = p_sec
            current_prayer = item
        diff = p_sec - now_sec
        if diff <= 0:
            diff += 86400
        if diff < best_diff:
            best_diff = diff
            hrs = diff // 3600
            mins = (diff % 3600) // 60
            secs = diff % 60
            best = {
                **item,
                "countdown": f"{hrs:02d}h {mins:02d}m {secs:02d}s",
                "remaining_text": f"{hrs:02d}h {mins:02d}m {secs:02d}s",
            }

    if best is not None:
        if current_prayer is None and salah_items:
            current_prayer = salah_items[-1]  # Before Fajr -> Isha period
        best["current_key"] = current_prayer["key"] if current_prayer else ""
        best["current_en"] = current_prayer["en"] if current_prayer else ""
        best["current_ar"] = current_prayer["ar"] if current_prayer else ""
        best["current_hi"] = current_prayer["hi"] if current_prayer else ""
    return best


def _normalize_response(payload: dict[str, Any], label: str, fallback_tz: str, method: int, school: int) -> dict[str, Any]:
    data = payload.get("data") or {}
    raw_timings = data.get("timings") or {}
    date_info = data.get("date") or {}
    greg = date_info.get("gregorian") or {}
    hijri = date_info.get("hijri") or {}
    meta = data.get("meta") or {}

    resolved_tz = meta.get("timezone") or fallback_tz or "UTC"
    prayers: list[dict[str, str]] = []
    for item in PRAYER_META:
        t24 = _clean_time(raw_timings.get(item["key"], ""))
        prayers.append(
            {
                **item,
                "time_24": t24,
                "time_12": _format_12h(t24),
            }
        )

    hijri_month = (hijri.get("month") or {}).get("en", "")
    hijri_date = f"{hijri.get('day', '')} {hijri_month} {hijri.get('year', '')} AH".strip()
    greg_date = greg.get("date") or date_info.get("readable") or ""
    method_name = (meta.get("method") or {}).get("name", "")

    return {
        "ok": True,
        "location_label": label,
        "timezone": resolved_tz,
        "method": method,
        "method_name": method_name,
        "school": school,
        "gregorian_date": greg_date,
        "gregorian_readable": date_info.get("readable") or greg_date,
        "hijri_date": hijri_date,
        "prayers": prayers,
        "imsak_12": _format_12h(_clean_time(raw_timings.get("Imsak", ""))),
        "midnight_12": _format_12h(_clean_time(raw_timings.get("Midnight", ""))),
        "next_prayer": compute_next_prayer(prayers, resolved_tz),
    }


def _cache_get(key: tuple) -> dict[str, Any] | None:
    entry = _CACHE.get(key)
    if not entry:
        return None
    expires_at, data = entry
    if time.monotonic() > expires_at:
        _CACHE.pop(key, None)
        return None
    return data


def _cache_set(key: tuple, value: dict[str, Any]) -> None:
    if len(_CACHE) > 200:
        _CACHE.clear()
    _CACHE[key] = (time.monotonic() + CACHE_TTL_SECONDS, value)


def fetch_prayer_times_by_city(
    city: str,
    country: str,
    timezone_str: str | None = None,
    method: int = 1,
    school: int = 1,
) -> dict[str, Any]:
    """Fetch verified prayer times from AlAdhan by city, country, and optional timezone."""
    safe_city = (city or DEFAULT_PRESET["city"]).strip()[:80]
    safe_country = (country or DEFAULT_PRESET["country"]).strip()[:80]
    safe_method = method if method in VALID_METHOD_IDS else 1
    safe_school = school if school in VALID_SCHOOL_IDS else 1
    safe_tz = timezone_str.strip() if timezone_str and is_valid_timezone(timezone_str.strip()) else ""

    today_key = datetime.utcnow().strftime("%Y-%m-%d")
    cache_key = ("city", safe_city.lower(), safe_country.lower(), safe_tz, safe_method, safe_school, today_key)
    cached = _cache_get(cache_key)
    if cached:
        # Refresh next_prayer live so cached prayer tables always show the current upcoming Salah
        return {**cached, "next_prayer": compute_next_prayer(cached.get("prayers", []), cached.get("timezone", "UTC"))}

    params: dict[str, Any] = {
        "city": safe_city,
        "country": safe_country,
        "method": safe_method,
        "school": safe_school,
    }
    if safe_tz:
        params["timezonestring"] = safe_tz

    try:
        resp = requests.get(ALADHAN_CITY_URL, params=params, timeout=REQUEST_TIMEOUT_SECONDS)
        resp.raise_for_status()
        payload = resp.json()
        if payload.get("code") != 200:
            return {"ok": False, "error": "Prayer time service returned an unexpected response."}
    except Exception:
        return {"ok": False, "error": "Unable to reach the prayer time service right now. Please try again."}

    label = f"{safe_city}, {safe_country}"
    result = _normalize_response(payload, label=label, fallback_tz=safe_tz or "UTC", method=safe_method, school=safe_school)
    _cache_set(cache_key, result)
    return result


def fetch_prayer_times_by_coords(
    latitude: float,
    longitude: float,
    timezone_str: str | None = None,
    method: int = 1,
    school: int = 1,
) -> dict[str, Any]:
    """Fetch verified prayer times from AlAdhan by GPS coordinates."""
    if not (-90.0 <= latitude <= 90.0 and -180.0 <= longitude <= 180.0):
        return {"ok": False, "error": "Invalid latitude or longitude coordinates."}

    safe_method = method if method in VALID_METHOD_IDS else 1
    safe_school = school if school in VALID_SCHOOL_IDS else 1
    safe_tz = timezone_str.strip() if timezone_str and is_valid_timezone(timezone_str.strip()) else ""

    lat_r = round(latitude, 3)
    lon_r = round(longitude, 3)
    today_key = datetime.utcnow().strftime("%Y-%m-%d")
    cache_key = ("coords", lat_r, lon_r, safe_tz, safe_method, safe_school, today_key)
    cached = _cache_get(cache_key)
    if cached:
        # Refresh next_prayer live so cached prayer tables always show the current upcoming Salah
        return {**cached, "next_prayer": compute_next_prayer(cached.get("prayers", []), cached.get("timezone", "UTC"))}

    params: dict[str, Any] = {
        "latitude": lat_r,
        "longitude": lon_r,
        "method": safe_method,
        "school": safe_school,
    }
    if safe_tz:
        params["timezonestring"] = safe_tz

    try:
        resp = requests.get(ALADHAN_COORDS_URL, params=params, timeout=REQUEST_TIMEOUT_SECONDS)
        resp.raise_for_status()
        payload = resp.json()
        if payload.get("code") != 200:
            return {"ok": False, "error": "Prayer time service returned an unexpected response."}
    except Exception:
        return {"ok": False, "error": "Unable to reach the prayer time service right now. Please try again."}

    label = f"GPS Location ({lat_r:.2f}, {lon_r:.2f})"
    result = _normalize_response(payload, label=label, fallback_tz=safe_tz or "UTC", method=safe_method, school=safe_school)
    _cache_set(cache_key, result)
    return result
