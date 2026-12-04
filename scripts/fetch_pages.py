"""Fetch a public university web page and store its text as a corpus document.

The fee structure and academic calendar are published as web pages rather than
PDFs, so they need their own path into data/raw/.

    python scripts/fetch_pages.py
"""
from __future__ import annotations

import re
import sys
import urllib.request
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

import config  # noqa: E402

PAGES = [
    ("https://nu.edu.pk/Admissions/FeeStructure", "fees", "fee_structure_2026"),
    ("https://nu.edu.pk/Admissions/Schedule", "calendar", "academic_schedule_2026"),
]

UA = "Mozilla/5.0 (Windows NT 10.0; Win64; x64)"


def html_to_text(html: str) -> str:
    html = re.sub(r"(?is)<(script|style|noscript|svg)[^>]*>.*?</\1>", " ", html)
    html = re.sub(r"(?i)<br\s*/?>|</(p|div|tr|li|h[1-6])>", "\n", html)
    html = re.sub(r"(?s)<[^>]+>", " ", html)
    html = (html.replace("&nbsp;", " ").replace("&amp;", "&")
                .replace("&lt;", "<").replace("&gt;", ">")
                .replace("&#39;", "'").replace("&quot;", '"'))
    text = "\n".join(re.sub(r"[ \t]+", " ", l).strip() for l in html.splitlines())
    text = re.sub(r"\n{3,}", "\n\n", text)
    return text.strip()


def main() -> None:
    for url, category, name in PAGES:
        try:
            req = urllib.request.Request(url, headers={"User-Agent": UA})
            with urllib.request.urlopen(req, timeout=60) as resp:
                html = resp.read().decode("utf-8", errors="ignore")
        except Exception as exc:  # noqa: BLE001
            print(f"  [FAIL] {url}: {exc}")
            continue

        text = html_to_text(html)
        if len(text.split()) < 60:
            print(f"  [skip] {url}: only {len(text.split())} words extracted")
            continue

        folder = config.DATA_RAW / category
        folder.mkdir(parents=True, exist_ok=True)
        (folder / f"{name}.txt").write_text(
            f"# SOURCE: {url} (retrieved by scripts/fetch_pages.py)\n\n{text}\n",
            encoding="utf-8",
        )
        print(f"  [ok] {name}.txt  {len(text.split())} words -> {folder.name}/")


if __name__ == "__main__":
    main()
