"""Extract text from PDFs dropped into data/raw/.

The real university documents are PDFs. build_index.py only reads .txt/.md, so
this converts them first. Each PDF becomes a .txt beside it, plus a one-line
provenance header recording the source file and page count.

    python scripts/extract_pdfs.py            # convert everything new
    python scripts/extract_pdfs.py --force    # re-convert everything

Page numbers are preserved in the header where a PDF has several pages, because
the report cites [Source, p.N].
"""
from __future__ import annotations

import argparse
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

import config


def extract_one(pdf: Path) -> tuple[bool, str]:
    try:
        from pypdf import PdfReader
    except ImportError:
        return False, "pypdf not installed — run: pip install pypdf"

    try:
        reader = PdfReader(str(pdf))
        pages = [(p.extract_text() or "").strip() for p in reader.pages]
    except Exception as exc:  # noqa: BLE001
        return False, f"unreadable ({type(exc).__name__}: {exc})"

    body_parts = []
    for i, text in enumerate(pages, start=1):
        if not text:
            continue
        if len(pages) > 1:
            body_parts.append(f"\n[p.{i}]\n{text}")
        else:
            body_parts.append(text)

    body = "\n".join(body_parts).strip()
    if len(body) < 200:
        return False, f"almost no text extracted ({len(body)} chars) — may be a scanned image; needs OCR"

    out = pdf.with_suffix(".txt")
    out.write_text(
        f"# SOURCE: {pdf.name} ({len(pages)} pages, extracted by scripts/extract_pdfs.py)\n\n{body}\n",
        encoding="utf-8",
    )
    return True, f"{len(pages)} pages, {len(body)} chars -> {out.name}"


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--force", action="store_true", help="rebuild .txt even if it exists")
    args = ap.parse_args()

    pdfs = sorted(config.DATA_RAW.rglob("*.pdf"))
    if not pdfs:
        print(f"No PDFs under {config.DATA_RAW}")
        return

    ok = skipped = failed = 0
    for pdf in pdfs:
        target = pdf.with_suffix(".txt")
        if target.exists() and not args.force:
            skipped += 1
            print(f"  [skip] {pdf.name} (already converted)")
            continue
        good, msg = extract_one(pdf)
        print(f"  [{'ok' if good else 'FAIL'}] {pdf.name}: {msg}")
        ok += good
        failed += not good

    print(f"\n{ok} converted, {skipped} skipped, {failed} failed")
    if failed:
        print("Files that failed usually need OCR (scanned pages) — ask the group "
              "to supply a text-based version instead of screenshotting a PDF.")
        sys.exit(1)


if __name__ == "__main__":
    main()
