"""Throwaway: re-point the two gold labels that moved during re-splitting."""
from __future__ import annotations

import json
from pathlib import Path

TESTSET = Path(__file__).resolve().parent.parent / "eval" / "testset.jsonl"

PATCH = {
    10: {"gold_chunk_ids": ["academic_policy/academic_assessment"], "reference_answer": ""},
    14: {"gold_chunk_ids": ["academic_policy/medium_of_instruction"], "reference_answer": ""},
}

rows = [json.loads(l) for l in TESTSET.read_text(encoding="utf-8").splitlines() if l.strip()]
for r in rows:
    if r["id"] in PATCH:
        r.update(PATCH[r["id"]])
        print(f"q{r['id']}: gold -> {r['gold_chunk_ids'][0]}")

TESTSET.write_text("\n".join(json.dumps(r, ensure_ascii=False) for r in rows) + "\n", encoding="utf-8")
print("patched")
