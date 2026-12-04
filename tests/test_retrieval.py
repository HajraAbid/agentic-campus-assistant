"""Retrieval smoke test.

Checks that a documentary question retrieves a chunk from the document the test
set says answers it. This is a coarse recall@3 check with no query rewriting, so
it exercises the index directly rather than the retrieval agent — the real
measurement uses gold_chunk_ids from eval/testset.jsonl.

    python -m pytest tests/ -q
    python tests/test_retrieval.py
"""
from __future__ import annotations

import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from retrieval import index  # noqa: E402

ROOT = Path(__file__).resolve().parent.parent
TESTSET = ROOT / "eval" / "testset.jsonl"

LIMIT = 10


def cases() -> list[tuple[str, str]]:
    """The first ten documentary questions, with the document that answers each."""
    out = []
    for line in TESTSET.read_text(encoding="utf-8").splitlines():
        if not line.strip():
            continue
        item = json.loads(line)
        gold = item.get("gold_chunk_ids") or []
        if gold:
            out.append((item["question"], gold[0].split("#")[0]))
        if len(out) == LIMIT:
            break
    return out


def run() -> list[tuple[str, str, list[tuple[str, float]], bool]]:
    results = []
    for query, expected in cases():
        hits = index.search(query, k=3)
        found = any(expected in h["source"] for h in hits)
        results.append((query, expected, [(h["source"], h["score"]) for h in hits], found))
    return results


def test_retrieval_smoke() -> None:
    got = run()
    misses = [q for q, _, _, hit in got if not hit]
    assert got, "test set has no documentary questions"
    assert not misses, f"{len(misses)} of {len(got)} queries missed the gold document in top-3: {misses}"


def main() -> None:
    got = run()
    print(f"backend: {index.backend_name()}\n")
    for query, expected, hits, found in got:
        print(f"[{'PASS' if found else 'MISS'}] {query}")
        print(f"        expected~{expected}")
        print(f"        got {hits}\n")
    hits = sum(1 for *_, found in got if found)
    print(f"{hits}/{len(got)} queries retrieved the expected document in top-3")
    if hits != len(got):
        sys.exit(1)


if __name__ == "__main__":
    main()
