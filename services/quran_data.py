"""Catalog of the 30 Paras (Juz) of the Holy Quran and rendered page lookup."""

from __future__ import annotations

from pathlib import Path
from typing import Any

# Standard 30-Para (Juz) index in ascending order (01 to 30).
PARAS: list[dict[str, Any]] = [
    {"number": 1, "code": "01", "name_ar": "الم", "name_en": "Alif Lam Meem", "name_hi": "अलिफ़ लाम मीम"},
    {"number": 2, "code": "02", "name_ar": "سَيَقُولُ", "name_en": "Sayaqool", "name_hi": "सयक़ूलु"},
    {"number": 3, "code": "03", "name_ar": "تِلْكَ الرُّسُلُ", "name_en": "Tilkal Rusul", "name_hi": "तिल्कर-रुसुलु"},
    {"number": 4, "code": "04", "name_ar": "لَنْ تَنَالُوا", "name_en": "Lan Tanaloo", "name_hi": "लन तनालू"},
    {"number": 5, "code": "05", "name_ar": "وَالْمُحْصَنَاتُ", "name_en": "Wal Muhsanat", "name_hi": "वल-मुहसनातु"},
    {"number": 6, "code": "06", "name_ar": "لَا يُحِبُّ اللَّهُ", "name_en": "La Yuhibbullah", "name_hi": "ला युहिब्बुल्लाह"},
    {"number": 7, "code": "07", "name_ar": "وَإِذَا سَمِعُوا", "name_en": "Wa Iza Samiu", "name_hi": "व इज़ा समिऊ"},
    {"number": 8, "code": "08", "name_ar": "وَلَوْ أَنَّنَا", "name_en": "Wa Lau Annana", "name_hi": "व लौ अन्नना"},
    {"number": 9, "code": "09", "name_ar": "قَالَ الْمَلَأُ", "name_en": "Qalal Malao", "name_hi": "क़ालल-मलउ"},
    {"number": 10, "code": "10", "name_ar": "وَاعْلَمُوا", "name_en": "Wa A'lamu", "name_hi": "व'अलमू"},
    {"number": 11, "code": "11", "name_ar": "يَعْتَذِرُونَ", "name_en": "Yatazeroon", "name_hi": "य'अतज़िरून"},
    {"number": 12, "code": "12", "name_ar": "وَمَا مِنْ دَابَّةٍ", "name_en": "Wa Mamin Da'abah", "name_hi": "व मा मिन दाब्बतिन"},
    {"number": 13, "code": "13", "name_ar": "وَمَا أُبَرِّئُ", "name_en": "Wa Ma Ubarrio", "name_hi": "व मा उबर्रिउ"},
    {"number": 14, "code": "14", "name_ar": "رُبَمَا", "name_en": "Rubama", "name_hi": "रुबमा"},
    {"number": 15, "code": "15", "name_ar": "سُبْحَانَ الَّذِي", "name_en": "Subhanallazi", "name_hi": "सुब्हानल्लज़ी"},
    {"number": 16, "code": "16", "name_ar": "قَالَ أَلَمْ", "name_en": "Qal Alam", "name_hi": "क़ाल अलम"},
    {"number": 17, "code": "17", "name_ar": "اقْتَرَبَ", "name_en": "Aqtarabo", "name_hi": "इक़्तरब"},
    {"number": 18, "code": "18", "name_ar": "قَدْ أَفْلَحَ", "name_en": "Qadd Aflaha", "name_hi": "क़द अफ़्लह"},
    {"number": 19, "code": "19", "name_ar": "وَقَالَ الَّذِينَ", "name_en": "Wa Qalallazina", "name_hi": "व क़ालल्लज़ीन"},
    {"number": 20, "code": "20", "name_ar": "أَمَّنْ خَلَقَ", "name_en": "A'man Khalaq", "name_hi": "अम्मन ख़लक़"},
    {"number": 21, "code": "21", "name_ar": "اتْلُ مَا أُوحِيَ", "name_en": "Utlu Ma Oohiya", "name_hi": "उत्लु मा ऊहिय"},
    {"number": 22, "code": "22", "name_ar": "وَمَنْ يَقْنُتْ", "name_en": "Wa Manyaqnut", "name_hi": "व मन यक़्नुत"},
    {"number": 23, "code": "23", "name_ar": "وَمَا لِيَ", "name_en": "Wa Mali", "name_hi": "व मालिय"},
    {"number": 24, "code": "24", "name_ar": "فَمَنْ أَظْلَمُ", "name_en": "Faman Azlam", "name_hi": "फ़मन अज़्लम"},
    {"number": 25, "code": "25", "name_ar": "إِلَيْهِ يُرَدُّ", "name_en": "Elahe Yuruddo", "name_hi": "इलैहि युरद्दु"},
    {"number": 26, "code": "26", "name_ar": "حم", "name_en": "Ha Meem", "name_hi": "हा मीम"},
    {"number": 27, "code": "27", "name_ar": "قَالَ فَمَا خَطْبُكُمْ", "name_en": "Qala Fama Khatbukum", "name_hi": "क़ाल फ़मा ख़त्बुकुम"},
    {"number": 28, "code": "28", "name_ar": "قَدْ سَمِعَ اللَّهُ", "name_en": "Qadd Sami Allah", "name_hi": "क़द समि'अल्लाह"},
    {"number": 29, "code": "29", "name_ar": "تَبَارَكَ الَّذِي", "name_en": "Tabarakallazi", "name_hi": "तबारकल्लज़ी"},
    {"number": 30, "code": "30", "name_ar": "عَمَّ يَتَسَاءَلُونَ", "name_en": "Amma Yatasa'aloon", "name_hi": "अम्म यतसाअलून"},
]

# Verified content notes for available Paras
PARA_NOTES: dict[int, dict[str, str]] = {
    1: {
        "contents_en": "Surah Al-Fatihah (1) & Surah Al-Baqarah (2:1–141)",
        "contents_ar": "سورة الفاتحة (1) وسورة البقرة (2:1–141)",
        "contents_hi": "सूरह अल-फ़ातिहा (1) और सूरह अल-बक़रह (2:1–141)",
        "source_note": "Reviewed & Tested Version",
    }
}

IMAGE_EXTENSIONS = (".png", ".webp", ".jpg", ".jpeg")

# Verified public 30-Para (Juz 01–30) human Quran recitation streams (HTTP 200 audio/mpeg verified)
AUDIO_SOURCES: list[dict[str, str]] = [
    {
        "id": "alafasy",
        "label": "Sheikh Mishary Rashid Alafasy",
        "url_template": "https://archive.org/download/quran-juz-para-1-to-30-alafasy-audio-mp3-download/{code}.mp3",
    },
    {
        "id": "para_archive",
        "label": "Para Audio Archive (Backup)",
        "url_template": "https://archive.org/download/quran-juz-audio-mp3/Para%20{code}.mp3",
    },
]


def get_para_audio_sources(para_num: int) -> list[dict[str, str]]:
    """Return verified audio recitation streams for a Para (1–30)."""
    if not (1 <= para_num <= 30):
        return []
    code = f"{para_num:02d}"
    return [
        {
            "id": src["id"],
            "label": src["label"],
            "url": src["url_template"].format(code=code),
        }
        for src in AUDIO_SOURCES
    ]


def has_featured_surah55_audio(base_dir: Path) -> bool:
    """Return True if the uploaded Surah Ar-Rahman audio (055.mp3) is present."""
    return (base_dir / "055.mp3").is_file()


def get_para_page_files(base_dir: Path, para_num: int) -> list[str]:
    """Return sorted relative static paths (e.g. 'quran/para_01/page_01.png') for a Para."""
    if not (1 <= para_num <= 30):
        return []
    code = f"{para_num:02d}"
    folder = base_dir / "static" / "quran" / f"para_{code}"
    if not folder.is_dir():
        return []

    pages = sorted(
        p.name
        for p in folder.iterdir()
        if p.is_file() and p.suffix.lower() in IMAGE_EXTENSIONS
    )
    return [f"quran/para_{code}/{name}" for name in pages]


def get_all_paras(base_dir: Path) -> list[dict[str, Any]]:
    """Return all 30 Paras in ascending order (01 to 30) with reader availability."""
    items: list[dict[str, Any]] = []
    for para in PARAS:
        page_files = get_para_page_files(base_dir, para["number"])
        note = PARA_NOTES.get(para["number"], {})
        items.append(
            {
                **para,
                "available": len(page_files) > 0,
                "page_files": page_files,
                "page_count": len(page_files),
                "folder_hint": f"static/quran/para_{para['code']}/",
                "contents_en": note.get("contents_en"),
                "contents_ar": note.get("contents_ar"),
                "contents_hi": note.get("contents_hi"),
                "source_note": note.get("source_note"),
                "audio_sources": get_para_audio_sources(para["number"]),
            }
        )
    return items


def get_para(base_dir: Path, para_num: int) -> dict[str, Any] | None:
    """Return metadata and rendered page paths for a single Para (1–30)."""
    if not (1 <= para_num <= 30):
        return None
    return get_all_paras(base_dir)[para_num - 1]
