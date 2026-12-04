"""Throwaway: which real document covers which topic (for gold chunk ids)."""
from __future__ import annotations

import re
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

import config  # noqa: E402

TERMS = {
    "attendance": ["attendance", "absent"],
    "grade points": ["grade point", "letter grade"],
    "late fee": ["late fee", "fee default", "late payment"],
    "refund": ["refund"],
    "fee due": ["due date", "fee is due", "fee shall be paid", "semester fee"],
    "scholarship": ["scholarship", "financial aid", "need based"],
    "exam rules": ["examination hall", "invigilator", "unfair means"],
    "probation": ["probation", "academic warning"],
    "credit hours": ["credit hours", "credit hour"],
    "withdraw": ["withdraw", "drop a course", "w grade"],
    "plagiarism": ["plagiarism", "academic dishonesty"],
    "recheck": ["recheck", "re-check", "rechecking"],
    "semester dates": ["semester begins", "semester start", "fall semester"],
    "registration": ["registration", "register"],
    "add/drop": ["add and drop", "add/drop", "add or drop"],
    "finals": ["final examination", "final exam"],
    "hostel": ["hostel", "residence"],
    "library": ["library"],
}

docs = {(p.parent.name, p.stem): p.read_text(encoding="utf-8", errors="ignore").lower()
        for p in config.DATA_RAW.rglob("*.txt") if p.name != "SOURCES.md"}

for label, words in TERMS.items():
    scored = []
    for (cat, stem), text in docs.items():
        score = sum(len(re.findall(re.escape(w), text)) for w in words)
        if score:
            scored.append((score, f"{cat}/{stem}"))
    scored.sort(reverse=True)
    print(f"{label:15} -> " + ", ".join(f"{s}:{n}" for s, n in scored[:3]) if scored else f"{label:15} -> none")
