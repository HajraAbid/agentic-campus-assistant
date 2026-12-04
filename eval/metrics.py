"""Deterministic metrics that need no LLM judge.

  recall@k     — was a gold chunk retrieved in the top k?
  tool accuracy — did the tool questions produce the reference value?
  refusal rate  — did out-of-scope questions get refused?

Reads eval/results.csv (written by run_eval.py) and prints a summary table.

    python eval/metrics.py
"""
from __future__ import annotations

import csv
import re
from pathlib import Path

RESULTS = Path(__file__).resolve().parent / "results.csv"
JUDGED = Path(__file__).resolve().parent / "judged.csv"

REFUSAL_MARKERS = (
    "don't have enough information",
    "do not have enough information",
    "cannot answer",
    "can't answer",
    "not able to answer",
)


def _split(value: str) -> list[str]:
    return [v for v in (value or "").split(";") if v]


def recall_at(rows: list[dict], k: int) -> tuple[int, int]:
    """A gold source counts as retrieved if any top-k chunk comes from it.

    Gold ids name a document ("category/section"); retrieved ids are chunks
    ("category/section#3"), so the comparison is by prefix.
    """
    hit = total = 0
    for r in rows:
        gold = _split(r.get("gold_chunk_ids", ""))
        if not gold:
            continue
        retrieved = _split(r.get("retrieved_ids", ""))[:k]
        total += 1
        if any(g.split("#")[0] in r_ for g in gold for r_ in retrieved):
            hit += 1
    return hit, total


def _numbers(text: str) -> list[float]:
    return [float(n.replace(",", "")) for n in re.findall(r"-?\d+(?:[\d,]*)(?:\.\d+)?", text or "")]


def tool_accuracy(rows: list[dict]) -> tuple[int, int]:
    hit = total = 0
    for r in rows:
        if r.get("needs_tool", "").lower() != "true":
            continue
        total += 1
        expected = _numbers(r.get("reference_answer", ""))
        if not expected:
            continue
        got = _numbers(r.get("answer", ""))
        if any(abs(e - g) < 0.011 for e in expected for g in got):
            hit += 1
    return hit, total


def refusal_rate(rows: list[dict]) -> tuple[int, int]:
    hit = total = 0
    for r in rows:
        if r.get("out_of_scope", "").lower() != "true":
            continue
        total += 1
        if any(m in (r.get("answer", "") or "").lower() for m in REFUSAL_MARKERS):
            hit += 1
    return hit, total


def pct(hit: int, total: int) -> str:
    return f"{hit}/{total} ({100 * hit / total:.0f}%)" if total else "n/a"


def judge_scores() -> dict[str, tuple[float, float]]:
    """Mean correctness and faithfulness per mode, from the LLM judge.

    metrics.py is described as the command that prints everything the report
    reports; until this existed it printed neither of the judge's two columns,
    so the numbers had to be read from somewhere else during the demo.
    """
    if not JUDGED.exists():
        return {}
    agg: dict[str, dict[str, list[float]]] = {}
    with JUDGED.open(encoding="utf-8") as fh:
        for r in csv.DictReader(fh):
            if r.get("status") == "error":
                continue
            bucket = agg.setdefault(r["mode"], {"correctness": [], "faithfulness": []})
            for col in ("correctness", "faithfulness"):
                try:
                    if r.get(col):
                        bucket[col].append(float(r[col]))
                except ValueError:
                    pass
    return {m: (sum(v["correctness"]) / len(v["correctness"]) if v["correctness"] else 0.0,
                sum(v["faithfulness"]) / len(v["faithfulness"]) if v["faithfulness"] else 0.0)
            for m, v in agg.items() if v["correctness"]}


def main() -> None:
    if not RESULTS.exists():
        raise SystemExit(f"{RESULTS} not found. Run eval/run_eval.py first.")

    with RESULTS.open(encoding="utf-8") as fh:
        rows = list(csv.DictReader(fh))

    by_mode: dict[str, list[dict]] = {}
    errored: dict[str, int] = {}
    for r in rows:
        if r.get("status") == "error":
            errored[r["mode"]] = errored.get(r["mode"], 0) + 1
            continue
        by_mode.setdefault(r["mode"], []).append(r)

    judged = judge_scores()

    for mode, mrows in by_mode.items():
        print(f"\n=== {mode}  ({len(mrows)} questions) ===")
        if errored.get(mode):
            print(f"  ⚠️  {errored[mode]} rows excluded (status=error — likely missing API key)")
        if mode == "v1_llm_only":
            print("  recall         n/a (this baseline performs no retrieval)")
        else:
            for k in (1, 3, 5):
                h, t = recall_at(mrows, k)
                print(f"  recall@{k}       {pct(h, t)}")
        if mode in judged:
            corr, faith = judged[mode]
            print(f"  correctness    {corr:.2f} / 5  (LLM judge)")
            print(f"  faithfulness   {faith:.2f} / 5")
        h, t = tool_accuracy(mrows)
        print(f"  tool accuracy  {pct(h, t)}")
        h, t = refusal_rate(mrows)
        print(f"  refusal rate   {pct(h, t)}")


if __name__ == "__main__":
    main()
