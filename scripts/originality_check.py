"""Check the report for text copied from the indexed corpus.

Turnitin compares a submission against everything it can reach. We cannot run
Turnitin, but we can run the comparison that matters most for this project: the
report against the 41 university documents the system was built on, which are the
likeliest source of accidental verbatim overlap.

Method: an eight-word window is long enough that a match is copying rather than
coincidence, and short enough to catch a lifted sentence with a word changed at
each end. Every window in the report is looked up in a set built from the corpus.

    python scripts/originality_check.py
    python scripts/originality_check.py --window 6 --min-words 6
"""
from __future__ import annotations

import argparse
import re
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

import config  # noqa: E402
from docx import Document  # noqa: E402

ROOT = Path(__file__).resolve().parent.parent
REPORT = ROOT / "report" / "Group1_Agentic_Campus_Assistant_Report.docx"

# Text that is quoted on purpose, and is attributed where it appears.
ALLOWED = [
    "i don't have enough information in the available university documents to answer that",
]


def words(text: str) -> list[str]:
    text = text.lower()
    text = re.sub(r"[^\w\s]", " ", text)
    return text.split()


def shingles(tokens: list[str], n: int) -> set[str]:
    return {" ".join(tokens[i:i + n]) for i in range(len(tokens) - n + 1)}


def corpus_index(n: int) -> dict[str, str]:
    """Every n-word window in the corpus, mapped to the document it came from."""
    index: dict[str, str] = {}
    for path in sorted(config.DATA_RAW.rglob("*.txt")):
        if path.name == "SOURCES.md":
            continue
        for s in shingles(words(path.read_text(encoding="utf-8", errors="ignore")), n):
            index.setdefault(s, path.relative_to(config.DATA_RAW).as_posix())
    return index


def report_blocks() -> list[tuple[str, str]]:
    """(location, text) for every paragraph and table cell in the report."""
    doc = Document(REPORT)
    out = []
    for i, p in enumerate(doc.paragraphs):
        if p.text.strip():
            out.append((f"paragraph {i}", p.text))
    for t, table in enumerate(doc.tables, start=1):
        for r, row in enumerate(table.rows):
            for c, cell in enumerate(row.cells):
                if cell.text.strip():
                    out.append((f"table {t} cell {r},{c}", cell.text))
    return out


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--window", type=int, default=8)
    ap.add_argument("--min-words", type=int, default=8,
                    help="skip blocks shorter than this; a five-word caption cannot be copied")
    args = ap.parse_args()

    if not REPORT.exists():
        raise SystemExit(f"{REPORT} not found — build the report first.")

    index = corpus_index(args.window)
    blocks = report_blocks()

    checked = 0
    hits: list[tuple[str, str, str]] = []
    longest = 0

    for where, text in blocks:
        toks = words(text)
        if len(toks) < args.min_words:
            continue
        if any(a in " ".join(toks) for a in ALLOWED):
            continue
        checked += 1
        found = [f" ".join(toks[i:i + args.window])
                 for i in range(len(toks) - args.window + 1)
                 if " ".join(toks[i:i + args.window]) in index]
        if found:
            for f in found:
                hits.append((where, f, index[f]))
                longest = max(longest, args.window)

    print(f"report blocks checked : {checked}")
    print(f"corpus windows indexed: {len(index):,}")
    print(f"window length         : {args.window} words")
    print()
    if not hits:
        print("No overlapping run of {} words found between the report and the "
              "corpus.".format(args.window))
        print("Nothing in the report reproduces the university documents verbatim.")
        return

    print(f"{len(hits)} overlapping runs found:\n")
    seen = set()
    for where, phrase, source in hits:
        key = (where, phrase)
        if key in seen:
            continue
        seen.add(key)
        print(f"  {where}")
        print(f"    \"{phrase}\"")
        print(f"    from {source}\n")
    print("Rewrite these as paraphrase, or quote them and name the document.")


if __name__ == "__main__":
    main()
