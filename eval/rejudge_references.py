"""Re-judge the rows whose reference answer changed.

The judge scores an answer against a reference, so correcting a reference
invalidates that row's score in every mode. This re-scores only those rows and
writes judged.csv after each one, so a rate limit part-way through loses
nothing already paid for.

    python eval/rejudge_references.py
"""
from __future__ import annotations

import csv
import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

import llm  # noqa: E402
from eval.judge import judge_one  # noqa: E402

HERE = Path(__file__).resolve().parent
JUDGED = HERE / "judged.csv"
TESTSET = HERE / "testset.jsonl"


def main() -> None:
    if not JUDGED.exists():
        raise SystemExit(f"{JUDGED} not found — run eval/judge.py first.")

    tests = {json.loads(l)["id"]: json.loads(l)
             for l in TESTSET.read_text(encoding="utf-8").splitlines() if l.strip()}

    with JUDGED.open(encoding="utf-8") as fh:
        rows = list(csv.DictReader(fh))
    fields = list(rows[0].keys())

    stale = [r for r in rows
             if tests[int(r["id"])].get("reference_answer", "") != r.get("reference_answer", "")]

    if not stale:
        print("Nothing to re-judge — judged.csv already matches the test set.")
        return

    print(f"{len(stale)} rows to re-judge across {len({r['mode'] for r in stale})} modes")

    def save() -> None:
        with JUDGED.open("w", newline="", encoding="utf-8") as fh:
            w = csv.DictWriter(fh, fieldnames=fields)
            w.writeheader()
            w.writerows(rows)

    for n, r in enumerate(stale, start=1):
        t = tests[int(r["id"])]
        scores = judge_one(t["question"], t["reference_answer"], r["answer"],
                           r.get("context", ""))
        if scores.get("correctness") is None:
            print(f"  q{r['id']} [{r['mode']}] FAILED: {scores.get('reason')}")
            print("stopping — nothing further attempted, progress saved")
            save()
            raise SystemExit(1)
        r["reference_answer"] = t["reference_answer"]
        r.update({k: v for k, v in scores.items() if k in fields})
        save()
        print(f"  [{n}/{len(stale)}] q{r['id']:>2} [{r['mode']}] -> {scores['correctness']}")

    print(f"\nWrote {JUDGED}")


if __name__ == "__main__":
    main()
