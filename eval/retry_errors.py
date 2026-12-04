"""Re-run only the rows that failed, and merge them back.

The free Groq tier throttles on tokens per minute, so a long evaluation can lose
a few rows to 429s near the end. Re-running all 90 would pay for the 86 that
already succeeded, so this reads results.csv, retries only `status=error`, and
writes the file back.

    python eval/retry_errors.py
    python eval/retry_errors.py --pause 3     # seconds between calls
"""
from __future__ import annotations

import argparse
import csv
import json
import sys
import time
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from graph import run_pipeline  # noqa: E402

HERE = Path(__file__).resolve().parent
RESULTS = HERE / "results.csv"
TESTSET = HERE / "testset.jsonl"


def load_tests() -> dict[int, dict]:
    return {
        json.loads(line)["id"]: json.loads(line)
        for line in TESTSET.read_text(encoding="utf-8").splitlines()
        if line.strip()
    }


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--pause", type=float, default=2.0)
    args = ap.parse_args()

    if not RESULTS.exists():
        raise SystemExit(f"{RESULTS} not found. Run eval/run_eval.py first.")

    with RESULTS.open(encoding="utf-8") as fh:
        rows = list(csv.DictReader(fh))
    fields = list(rows[0].keys())

    tests = load_tests()
    todo = [i for i, r in enumerate(rows) if r.get("status") == "error"]
    if not todo:
        print("Nothing to retry — every row succeeded.")
        return

    print(f"Retrying {len(todo)} failed rows")

    for n, i in enumerate(todo, start=1):
        row = rows[i]
        item = tests.get(int(row["id"]))
        if item is None:
            print(f"  [{n}/{len(todo)}] q{row['id']} skipped — not in test set")
            continue

        try:
            out = run_pipeline(item["question"], mode=row["mode"])
            row.update({
                "status": "ok",
                "answer": out.get("answer", ""),
                "route": out.get("route"),
                "retrieved_ids": ";".join(
                    c.get("chunk_id", "") for c in out.get("chunks", []) if c.get("chunk_id")
                ),
            })
            print(f"  [{n}/{len(todo)}] q{row['id']} [{row['mode']}] ok", flush=True)
        except Exception as exc:  # noqa: BLE001
            print(f"  [{n}/{len(todo)}] q{row['id']} [{row['mode']}] still failing: "
                  f"{type(exc).__name__}", flush=True)

        time.sleep(args.pause)

    with RESULTS.open("w", newline="", encoding="utf-8") as fh:
        writer = csv.DictWriter(fh, fieldnames=fields)
        writer.writeheader()
        writer.writerows(rows)

    still = sum(1 for r in rows if r.get("status") == "error")
    print(f"\nWrote {len(rows)} rows; {still} still failing")


if __name__ == "__main__":
    main()
