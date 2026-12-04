"""LLM judge: score answers 1-5 for correctness and faithfulness.

Reads eval/results.csv, writes eval/judged.csv.
Record config.JUDGE_MODEL in the report — it must be reproducible.
"""
from __future__ import annotations

import csv
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

import llm  # noqa: E402

RESULTS = Path(__file__).resolve().parent / "results.csv"
JUDGED = Path(__file__).resolve().parent / "judged.csv"

JUDGE_SYSTEM = """You grade a student answer against a reference answer.

Reply with ONE JSON object:
{"correctness": 1-5, "faithfulness": 1-5, "reason": "<one short sentence>"}

correctness: 5 = fully correct and complete, 1 = wrong or irrelevant.
  A clean refusal on an unanswerable question scores 5.
faithfulness: 5 = every claim traceable to the retrieved context, 1 = invented facts.
"""


def judge_one(question: str, reference: str, answer: str, context: str) -> dict:
    user = (f"QUESTION: {question}\n\nREFERENCE: {reference}\n\n"
            f"ANSWER: {answer}\n\nCONTEXT: {context}")
    try:
        return llm.chat_json(JUDGE_SYSTEM, user)
    except Exception as exc:  # noqa: BLE001
        return {"correctness": None, "faithfulness": None, "reason": f"error: {exc}"}


def main() -> None:
    if not RESULTS.exists():
        raise SystemExit(f"Run eval/run_eval.py first — {RESULTS} not found.")

    with RESULTS.open(encoding="utf-8") as fh:
        rows = list(csv.DictReader(fh))

    out_rows = []
    for row in rows:
        scores = judge_one(row["question"], row["reference_answer"], row["answer"],
                           row.get("context", ""))
        out_rows.append({**row, **scores})
        print(f"  q{row['id']} [{row['mode']}] -> {scores.get('correctness')}")

    with JUDGED.open("w", newline="", encoding="utf-8") as fh:
        writer = csv.DictWriter(fh, fieldnames=list(out_rows[0].keys()))
        writer.writeheader()
        writer.writerows(out_rows)

    print(f"\nWrote {JUDGED}")


if __name__ == "__main__":
    main()
