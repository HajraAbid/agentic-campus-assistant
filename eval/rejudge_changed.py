"""Re-judge only the rows whose answer changed after a fix.

Re-running the judge over all ninety rows costs quota for answers that were
already scored. This compares results.csv against judged.csv and re-scores only
the rows whose text differs.

    python eval/rejudge_changed.py
"""
from __future__ import annotations

import csv
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

import llm  # noqa: E402
from eval.judge import JUDGE_SYSTEM, judge_one  # noqa: E402

HERE = Path(__file__).resolve().parent
RESULTS = HERE / "results.csv"
JUDGED = HERE / "judged.csv"


def main() -> None:
    if not JUDGED.exists():
        raise SystemExit(f"{JUDGED} not found — run eval/judge.py first.")

    with RESULTS.open(encoding="utf-8") as fh:
        fresh = {(r["id"], r["mode"]): r for r in csv.DictReader(fh)}
    with JUDGED.open(encoding="utf-8") as fh:
        rows = list(csv.DictReader(fh))
    fields = list(rows[0].keys())

    stale = [r for r in rows
             if fresh.get((r["id"], r["mode"]), {}).get("answer") != r.get("answer")]

    if not stale:
        print("Nothing to re-judge — judged.csv matches results.csv.")
        return

    print(f"{len(stale)} rows changed since judging")
    for r in stale:
        src = fresh[(r["id"], r["mode"])]
        r["answer"] = src["answer"]
        r["retrieved_ids"] = src.get("retrieved_ids", "")
        scores = judge_one(src["question"], src.get("reference_answer", ""), src["answer"], "")
        r.update(scores)
        print(f"  q{r['id']:>2} [{r['mode']}] -> {scores.get('correctness')}")

    with JUDGED.open("w", newline="", encoding="utf-8") as fh:
        w = csv.DictWriter(fh, fieldnames=fields)
        w.writeheader()
        w.writerows(rows)
    print("judged.csv updated")


if __name__ == "__main__":
    main()
