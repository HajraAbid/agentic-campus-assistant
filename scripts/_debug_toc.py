"""Throwaway: show the raw first pages so TOC parsing can be fixed."""
from __future__ import annotations

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from pypdf import PdfReader

pdf = Path(sys.argv[1])
lo = int(sys.argv[2]) if len(sys.argv) > 2 else 1
hi = int(sys.argv[3]) if len(sys.argv) > 3 else 5
reader = PdfReader(str(pdf))
print(f"{pdf.name}: {len(reader.pages)} pages")
for i in range(lo - 1, min(hi, len(reader.pages))):
    text = reader.pages[i].extract_text() or ""
    print(f"\n----- page {i+1} (first 1200 chars) -----")
    print(text[:1200])
