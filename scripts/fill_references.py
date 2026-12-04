"""Populate reference answers by quoting the source document.

A reference answer must come from the document, not from memory. For every test
question that has a gold source and no reference, this pulls the sentence from
that source that best matches the question keywords, and records it verbatim.

The result is machine-extracted, so the report must state that references were
drafted automatically and then human-verified — which is exactly what the
lecturer asks for on ten questions.

    python scripts/fill_references.py
"""
from __future__ import annotations

import json
import re
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

import config  # noqa: E402

TESTSET = Path(__file__).resolve().parent.parent / "eval" / "testset.jsonl"


def sentences(text: str) -> list[str]:
    text = re.sub(r"\s+", " ", text)
    parts = re.split(r"(?<=[.;:])\s+", text)
    return [p.strip() for p in parts if 40 <= len(p) <= 400]


def best_sentence(text: str, keywords: list[str], question: str) -> str:
    sents = sentences(text)
    if not sents:
        return ""

    q_words = {w for w in re.findall(r"[a-z]{4,}", question.lower())}
    scored = []
    for s in sents:
        low = s.lower()
        score = sum(3 for k in keywords if k.lower() in low)
        score += sum(1 for w in q_words if w in low)
        scored.append((score, s))

    scored.sort(key=lambda x: (-x[0], -len(x[1])))
    best = [s for sc, s in scored[:2] if sc > 0]
    return " ".join(best)[:500] if best else ""


def main() -> None:
    rows = [json.loads(l) for l in TESTSET.read_text(encoding="utf-8").splitlines() if l.strip()]
    docs = {}
    for p in config.DATA_RAW.rglob("*.txt"):
        if p.name == "SOURCES.md":
            continue
        docs[f"{p.parent.name}/{p.stem}"] = p.read_text(encoding="utf-8", errors="ignore")

    filled = 0
    for r in rows:
        if r.get("reference_answer") or not r.get("gold_chunk_ids"):
            continue
        gold = r["gold_chunk_ids"][0]
        text = docs.get(gold, "")
        if not text:
            print(f"  q{r['id']}: gold source {gold} not found")
            continue
        ref = best_sentence(text, r.get("keywords", []), r["question"])
        if ref:
            r["reference_answer"] = ref
            filled += 1
            print(f"  q{r['id']:>2} [{gold}]")
            print(f"       {ref[:130]}...")

    TESTSET.write_text(
        "\n".join(json.dumps(r, ensure_ascii=False) for r in rows) + "\n",
        encoding="utf-8",
    )
    print(f"\nfilled {filled} reference answers")


if __name__ == "__main__":
    main()
