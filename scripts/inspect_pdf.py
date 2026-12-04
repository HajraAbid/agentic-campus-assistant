"""Look at a PDF's extracted text so the section splitter can be designed for it.

    python scripts/inspect_pdf.py <pdf> [chars]
"""
from __future__ import annotations

import sys
from pathlib import Path

from pypdf import PdfReader


def main() -> None:
    path = Path(sys.argv[1])
    n = int(sys.argv[2]) if len(sys.argv) > 2 else 2500
    reader = PdfReader(str(path))
    print(f"{path.name}: {len(reader.pages)} pages")

    text = "\n".join((p.extract_text() or "") for p in reader.pages)
    print(f"total chars: {len(text):,}")
    print("-" * 70)
    print(text[:n])
    print("-" * 70)

    # lines that look like headings: short, mostly capitalised or numbered
    lines = [l.strip() for l in text.splitlines() if l.strip()]
    cand = []
    for l in lines:
        if len(l) > 70 or len(l) < 4:
            continue
        letters = sum(c.isalpha() for c in l)
        if not letters:
            continue
        upper = sum(c.isupper() for c in l) / letters
        numbered = l[0].isdigit() or l[:3].strip().rstrip(".").isdigit()
        if upper > 0.55 or (numbered and len(l) < 60):
            cand.append(l)
    print(f"heading-like lines: {len(cand)}")
    for l in cand[:60]:
        print("  ", l)


if __name__ == "__main__":
    main()
