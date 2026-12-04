"""Run the (question, mode) pairs that are absent from results.csv entirely.

retry_errors.py only repairs rows marked status=error. A run that was stopped
mid-way leaves gaps instead, so those combinations have to be detected and
appended.

    python eval/fill_missing.py
    python eval/fill_missing.py --pause 6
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
MODES = ["v1_llm_only", "v2_rag_only", "v3_full"]


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--pause", type=float, default=5.0)
    args = ap.parse_args()

    tests = [json.loads(l) for l in TESTSET.read_text(encoding="utf-8").splitlines() if l.strip()]
    by_id = {t["id"]: t for t in tests}

    rows = []
    fields = ["id", "mode", "status", "question", "reference_answer", "answer",
              "route", "needs_tool", "out_of_scope", "retrieved_ids", "gold_chunk_ids"]
    if RESULTS.exists():
        with RESULTS.open(encoding="utf-8") as fh:
            reader = csv.DictReader(fh)
            fields = list(reader.fieldnames or fields)
            rows = list(reader)

    have = {(int(r["id"]), r["mode"]) for r in rows}
    missing = [(t["id"], m) for t in tests for m in MODES if (t["id"], m) not in have]

    if not missing:
        print("No gaps — results.csv is complete.")
        return

    print(f"{len(missing)} missing (question, mode) pairs")

    for n, (qid, mode) in enumerate(missing, start=1):
        item = by_id[qid]
        status = "ok"
        try:
            out = run_pipeline(item["question"], mode=mode)
        except Exception as exc:  # noqa: BLE001
            status = "error"
            out = {"answer": f"ERROR: {exc}", "citations": [], "route": None, "chunks": []}

        rows.append({
            "id": qid,
            "mode": mode,
            "status": status,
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
        })

        with RESULTS.open("w", newline="", encoding="utf-8") as fh:
            w = csv.DictWriter(fh, fieldnames=fields)
            w.writeheader()
            w.writerows(rows)

        print(f"  [{n}/{len(missing)}] q{qid} [{mode}] {status}", flush=True)
        time.sleep(args.pause)

    errs = sum(1 for r in rows if r.get("status") == "error")
    print(f"\n{len(rows)} rows total; {errs} still failing")


if __name__ == "__main__":
    main()
