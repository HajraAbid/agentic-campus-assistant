"""Throwaway: show what the real corpus retrieves for the test questions."""
from __future__ import annotations

import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from retrieval import index  # noqa: E402

TESTSET = Path(__file__).resolve().parent.parent / "eval" / "testset.jsonl"

rows = [json.loads(l) for l in TESTSET.read_text(encoding="utf-8").splitlines() if l.strip()]

print(f"backend: {index.backend_name()}\n")
for r in rows:
    if r.get("needs_tool") or r.get("out_of_scope"):
        continue
    hits = index.search(r["question"], k=3)
    print(f"q{r['id']:>2} {r['question'][:62]}")
    for h in hits:
        print(f"      {h['score']:.3f}  {h['source']}")
    print()
