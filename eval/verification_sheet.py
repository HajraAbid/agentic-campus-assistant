"""Build the manual-verification worksheet required by the brief.

The lecturer requires ten answers to be verified by hand against the source
documents. This writes a worksheet with the question, the system's answer, the
reference answer, the exact PDF and section to open, and the judge's score —
leaving only the human verdict blank.

    python eval/verification_sheet.py
"""
from __future__ import annotations

import csv
import json
import re
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

import config  # noqa: E402

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent
RESULTS = HERE / "results.csv"
JUDGED = HERE / "judged.csv"
TESTSET = HERE / "testset.jsonl"
MANUAL = HERE / "manual_verification.csv"
OUT = ROOT / "report" / "VERIFICATION_SHEET.md"

# a spread across the corpus: grading, fees, scholarship, honesty, probation,
# registration, library, degree, AI policy, admission
PICK = [1, 3, 5, 6, 8, 9, 12, 13, 15, 17]

PROVENANCE = re.compile(r"^#\s*SOURCE:\s*(.+?)(?:\s*\(|$)", re.MULTILINE)


def provenance(doc_id: str) -> str:
    path = config.DATA_RAW / f"{doc_id}.txt"
    if not path.exists():
        return "source file not found"
    head = path.read_text(encoding="utf-8", errors="ignore")[:400]
    m = PROVENANCE.search(head)
    return m.group(1).strip() if m else "provenance not recorded"


def main() -> None:
    tests = {json.loads(l)["id"]: json.loads(l)
             for l in TESTSET.read_text(encoding="utf-8").splitlines() if l.strip()}

    with RESULTS.open(encoding="utf-8") as fh:
        v3 = {int(r["id"]): r for r in csv.DictReader(fh) if r["mode"] == "v3_full"}

    judge = {}
    if JUDGED.exists():
        with JUDGED.open(encoding="utf-8") as fh:
            for r in csv.DictReader(fh):
                if r["mode"] == "v3_full":
                    judge[int(r["id"])] = r.get("correctness", "")

    human = {}
    if MANUAL.exists():
        with MANUAL.open(encoding="utf-8") as fh:
            human = {int(r["id"]): r for r in csv.DictReader(fh)}

    lines = [
        "# Manual verification worksheet",
        "",
        "The brief requires ten answers to be checked by hand against the source",
        "documents. Each entry names the question, the system's answer, the",
        "automatically extracted reference answer, the PDF and section to open, the",
        "judge's score, and the human verdict with the rule it was checked against.",
        "",
        f"Source PDFs: `{config.DATA_RAW / '_source_pdfs'}`",
        "",
        "Verdicts are stored in `eval/manual_verification.csv`; this worksheet is",
        "regenerated from it, so the two cannot disagree.",
        "",
        "---",
        "",
    ]

    done = passed = agreed = 0
    for n, qid in enumerate(PICK, start=1):
        t = tests.get(qid)
        r = v3.get(qid)
        if not t or not r:
            continue
        gold = (t.get("gold_chunk_ids") or [""])[0]
        h = human.get(qid)

        if h:
            ok = h["verdict"].strip().lower() == "pass"
            done += 1
            passed += ok
            agreed += str(int(float(judge[qid]))) == h["human_score"] if judge.get(qid) else 0
            mark = "☑ PASS" if ok else "☑ FAIL"
            line = (f"| {mark} — human {h['human_score']}/5, judge "
                    f"{h.get('judge_before', '?')} → {judge.get(qid, '?')} | {h['note']} |")
        else:
            line = "| ☐ PASS  ☐ FAIL |  |"

        lines += [
            f"## {n}. Question {qid}",
            "",
            f"**Question.** {t['question']}",
            "",
            f"**System answer.** {r['answer'].strip()}",
            "",
            f"**Reference answer (auto-extracted).** {t.get('reference_answer', '')[:400]}",
            "",
            f"**Open this.** `{provenance(gold)}`",
            "",
            f"**Source id.** `{gold}`",
            "",
            f"**Judge scored.** {judge.get(qid, 'n/a')} / 5",
            "",
            "| Correct? | Note |",
            "|---|---|",
            line,
            "",
            "---",
            "",
        ]

    lines += [
        "## Tally",
        "",
        "| Verified | Passed | Failed | Judge agreed exactly |",
        "|---|---|---|---|",
        f"| {done} | {passed} | {done - passed} | {agreed} of {done} |",
        "",
        "The judge-versus-human agreement rate is reported in Section VI-A of the",
        "report; it is computed from `eval/manual_verification.csv` at build time.",
        "",
    ]

    OUT.write_text("\n".join(lines), encoding="utf-8")
    print(f"wrote {OUT} ({len(PICK)} items)")


if __name__ == "__main__":
    main()
