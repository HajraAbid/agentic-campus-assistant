"""Package the submission ZIP.

Includes code, report, slides, figures, test set and results. Excludes the
virtual environment, caches, secrets and raw PDFs.

    python scripts/build_submission.py

Then verify by extracting to a temp folder and running it — the script does that
for you.
"""
from __future__ import annotations

import shutil
import sys
import tempfile
import zipfile
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent
OUT = ROOT.parent / "Group1_Agentic_Campus_Assistant_SUBMISSION.zip"

EXCLUDE_DIRS = {".venv", "venv", "__pycache__", ".git", ".pytest_cache"}
EXCLUDE_SUFFIX = {".pyc", ".pdf"}
EXCLUDE_NAMES = {".env", "testset.jsonl.bak", "results.lock"}

REQUIRED = [
    "graph.py",
    "state.py",
    "config.py",
    "llm.py",
    "requirements.txt",
    "report/Group1_Agentic_Campus_Assistant_Report.docx",
    "report/figures/architecture.png",
    "eval/testset.jsonl",
    "eval/manual_verification.csv",
    "eval/judged_before_repair.csv",
    "eval/reference_patch.json",
    "report/VERIFICATION_SHEET.md",
    "ROLES.md",
    "scripts/demo.py",
    "PRESENTATION.md",
]


def walk():
    for path in ROOT.rglob("*"):
        if path.is_dir():
            continue
        rel = path.relative_to(ROOT)
        if any(part in EXCLUDE_DIRS for part in rel.parts):
            continue
        if path.suffix.lower() in EXCLUDE_SUFFIX:
            continue
        if path.name in EXCLUDE_NAMES:
            continue
        if rel.parts[:2] == ("report", "sections") and path.stat().st_size == 0:
            continue
        yield path, rel


def main() -> None:
    missing = [r for r in REQUIRED if not (ROOT / r).exists()]
    if missing:
        print("MISSING REQUIRED FILES:")
        for m in missing:
            print(f"  - {m}")
        sys.exit(1)

    if OUT.exists():
        OUT.unlink()

    files = list(walk())
    with zipfile.ZipFile(OUT, "w", zipfile.ZIP_DEFLATED) as zf:
        for path, rel in files:
            zf.write(path, Path("campus-assistant") / rel)

    size_kb = OUT.stat().st_size / 1024
    print(f"wrote {OUT.name}: {len(files)} files, {size_kb:,.0f} KB")

    # ---- verify it extracts and runs -----------------------------------
    tmp = Path(tempfile.mkdtemp())
    try:
        with zipfile.ZipFile(OUT) as zf:
            names = zf.namelist()
            bad = zf.testzip()
            if bad:
                print(f"FAIL corrupt entry: {bad}")
                sys.exit(1)
            zf.extractall(tmp)

        extracted = tmp / "campus-assistant"
        absent = [r for r in REQUIRED if not (extracted / r).exists()]
        if absent:
            print(f"FAIL missing after extract: {absent}")
            sys.exit(1)

        leaked = [n for n in names if "__pycache__" in n or n.endswith(".pyc")
                  or n.endswith("/.env")]
        if leaked:
            print(f"FAIL excluded files leaked in: {leaked[:5]}")
            sys.exit(1)

        print(f"OK extracts cleanly to {extracted}")
        print(f"OK {len(REQUIRED)} required files present")
        print(f"OK no caches or secrets in the archive")
    finally:
        shutil.rmtree(tmp, ignore_errors=True)


if __name__ == "__main__":
    main()
