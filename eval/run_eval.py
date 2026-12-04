"""Run the 30-question test set across V1 / V2 / V3.

Output: eval/results.csv with one row per (question, mode).

    python eval/run_eval.py --mode v3_full
    python eval/run_eval.py --all
"""
from __future__ import annotations

import argparse
import csv
import json
import os
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

import config  # noqa: E402
from graph import run_pipeline  # noqa: E402

TESTSET = Path(__file__).resolve().parent / "testset.jsonl"
RESULTS = Path(__file__).resolve().parent / "results.csv"

MODES = ["v1_llm_only", "v2_rag_only", "v3_full"]


def load_testset() -> list[dict]:
    """One JSON object per line:
    {"id": 1, "question": "...", "reference_answer": "...",
     "gold_chunk_ids": ["..."], "needs_tool": false, "out_of_scope": false}
    """
    return [json.loads(line) for line in TESTSET.read_text(encoding="utf-8").splitlines() if line.strip()]


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--mode", choices=MODES)
    ap.add_argument("--all", action="store_true")
    ap.add_argument("--out", help="write to this path instead of eval/results.csv, "
                                  "so a clean re-run cannot destroy existing results")
    args = ap.parse_args()

    out_path = Path(args.out) if args.out else RESULTS

    # Two evaluations writing the same file at once silently corrupt it and mix
    # results from different models. Refuse rather than interleave.
    lock = out_path.with_suffix(".lock")
    if lock.exists():
        try:
            pid = int(lock.read_text().strip() or 0)
        except ValueError:
            pid = 0
        raise SystemExit(
            f"Another evaluation appears to be running (lock {lock}, pid {pid}).\n"
            f"If it is not, delete the lock file and re-run."
        )
    lock.write_text(str(os.getpid()), encoding="utf-8")

    modes = MODES if args.all else [args.mode or "v3_full"]
    items = load_testset()
    print(f"{len(items)} questions x {len(modes)} modes")
    print(f"generator: {config.LLM_MODEL}  ->  {out_path}")

    # Rows are written as they are produced, so a long run is observable and a
    # crash does not throw away the questions already paid for.
    writer = None
    count = 0
    with out_path.open("w", newline="", encoding="utf-8") as fh:
        for item in items:
            for mode in modes:
                status = "ok"
                try:
                    out = run_pipeline(item["question"], mode=mode)
                except Exception as exc:  # noqa: BLE001
                    status = "error"
                    out = {"answer": f"ERROR: {exc}", "citations": [], "route": None,
                           "chunks": [], "grounded": None}

                row = {
                    "id": item["id"],
                    "mode": mode,
                    "status": status,
                    # recorded per row so the report can state, and a reader can
                    # check, which model actually produced this answer
                    "generator_model": config.LLM_MODEL,
                    "question": item["question"],
                    "reference_answer": item.get("reference_answer", ""),
                    "answer": out.get("answer", ""),
                    "route": out.get("route"),
                    "needs_tool": item.get("needs_tool", False),
                    "out_of_scope": item.get("out_of_scope", False),
                    "retrieved_ids": ";".join(
                        c.get("chunk_id", "") for c in out.get("chunks", []) if c.get("chunk_id")
                    ),
                    "gold_chunk_ids": ";".join(item.get("gold_chunk_ids", [])),
                }
                if writer is None:
                    writer = csv.DictWriter(fh, fieldnames=list(row.keys()))
                    writer.writeheader()
                writer.writerow(row)
                fh.flush()
                count += 1
                print(f"  [{mode}] q{item['id']:<2} {status}", flush=True)

    lock.unlink(missing_ok=True)
    print(f"\nWrote {count} rows to {RESULTS}")
    print("Next: python eval/judge.py  (scores answers 1-5)")


if __name__ == "__main__":
    main()
