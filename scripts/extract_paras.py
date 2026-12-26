"""Extract Quran Para PDFs (Chapter01.pdf - Chapter30.pdf) into crisp, lightweight PNG pages.

Usage:
    python scripts/extract_paras.py

- Automatically detects and skips a text cover page (e.g. 'Holy Quran' on Chapter01.pdf page 1)
  while preserving every actual Quran page on Chapter02.pdf - Chapter30.pdf.
- Outputs lossless 1-bit PNGs at scale=2.0 (~1080x1512, ~35-45 KB/page) to static/quran/para_XX/.
- Leaves all original ChapterXX.pdf files completely untouched.
"""

from __future__ import annotations

import pathlib
import re
import sys

import pypdfium2 as pdfium

BASE_DIR = pathlib.Path(__file__).resolve().parent.parent
OUT_ROOT = BASE_DIR / "static" / "quran"
COVER_KEYWORDS = ("holy quran", "reviewed & tested", "reviewed and tested")
RENDER_SCALE = 2.0


def is_cover_page(page) -> bool:
    """Return True if a page is a plain English title cover rather than a Quran page."""
    text = page.get_textpage().get_text_range().strip().lower()
    if not text:
        return False
    return any(keyword in text for keyword in COVER_KEYWORDS)


def extract_para(pdf_path: pathlib.Path, para_num: int, force: bool = False) -> tuple[int, int]:
    """Extract one ChapterXX.pdf into static/quran/para_XX/page_YY.png.

    Returns (page_count, total_bytes).
    """
    out_dir = OUT_ROOT / f"para_{para_num:02d}"
    out_dir.mkdir(parents=True, exist_ok=True)

    pdf = pdfium.PdfDocument(str(pdf_path))
    start_idx = 1 if len(pdf) > 1 and is_cover_page(pdf[0]) else 0
    expected_pages = len(pdf) - start_idx

    existing = sorted(out_dir.glob("page_*.png"))
    if not force and len(existing) == expected_pages:
        total_bytes = sum(p.stat().st_size for p in existing)
        print(f"[SKIP] Para {para_num:02d}: already extracted ({expected_pages} pages, {total_bytes/1024:.0f} KB)")
        return expected_pages, total_bytes

    # Remove stale files only inside this para's generated image directory
    for old_file in existing:
        old_file.unlink()

    total_bytes = 0
    out_page = 0
    for idx in range(start_idx, len(pdf)):
        out_page += 1
        img = pdf[idx].render(scale=RENDER_SCALE).to_pil().convert("L").convert("1", dither=0)
        dest = out_dir / f"page_{out_page:02d}.png"
        img.save(dest, format="PNG", optimize=True)
        total_bytes += dest.stat().st_size

    skipped_note = " (skipped cover page 1)" if start_idx == 1 else ""
    print(f"[OK]   Para {para_num:02d} ({pdf_path.name}): {out_page} pages, {total_bytes/1024/1024:.2f} MB{skipped_note}")
    return out_page, total_bytes


def main() -> None:
    force = "--force" in sys.argv
    pattern = re.compile(r"^Chapter(\d{2})\.pdf$", re.IGNORECASE)
    found: list[tuple[int, pathlib.Path]] = []

    for path in sorted(BASE_DIR.glob("Chapter*.pdf")):
        match = pattern.match(path.name)
        if not match:
            continue
        para_num = int(match.group(1))
        if 1 <= para_num <= 30:
            found.append((para_num, path))

    if not found:
        print("No Chapter01.pdf - Chapter30.pdf files found.")
        return

    grand_pages = 0
    grand_bytes = 0
    for para_num, pdf_path in sorted(found):
        pages, size_bytes = extract_para(pdf_path, para_num, force=force)
        grand_pages += pages
        grand_bytes += size_bytes

    print(
        f"\nDONE: {len(found)} Paras | {grand_pages} pages | "
        f"{grand_bytes/1024/1024:.2f} MB total ({grand_bytes/grand_pages/1024:.1f} KB/page avg)"
    )


if __name__ == "__main__":
    main()
