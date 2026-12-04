"""Apply corrected reference answers to the test set.

The manual verification found seven automatically extracted reference answers
that misstate their source document. This replaces them with text written from
the document itself, and fixes the one gold identifier that pointed at the
master's handbook for an undergraduate question.

The original test set is kept as testset.jsonl.bak on the first run.

    python eval/apply_reference_patch.py          # apply
    python eval/apply_reference_patch.py --dry    # show what would change
"""
from __future__ import annotations

import json
import shutil
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
TESTSET = HERE / "testset.jsonl"
PATCH = HERE / "reference_patch.json"
BACKUP = HERE / "testset.jsonl.bak"


def main() -> None:
    dry = "--dry" in sys.argv
    patch = json.loads(PATCH.read_text(encoding="utf-8"))
    patch = {int(k): v for k, v in patch.items() if not k.startswith("_")}

    rows = [json.loads(l) for l in TESTSET.read_text(encoding="utf-8").splitlines() if l.strip()]
    changed = gold_changed = 0

    for r in rows:
        p = patch.get(r["id"])
        if not p:
            continue
        old = r.get("reference_answer", "")
        new = p["reference_answer"]
        if old != new:
            changed += 1
            if dry:
                print(f"q{r['id']}: {old[:70]!r}\n     -> {new[:70]!r}")
            r["reference_answer"] = new
            r["reference_verified"] = True
            r["reference_note"] = p["why"]
        if "gold_chunk_ids" in p and r.get("gold_chunk_ids") != p["gold_chunk_ids"]:
            gold_changed += 1
            if dry:
                print(f"q{r['id']}: gold {r.get('gold_chunk_ids')} -> {p['gold_chunk_ids']}")
            r["gold_chunk_ids"] = p["gold_chunk_ids"]

    if dry:
        print(f"\n{changed} references and {gold_changed} gold labels would change.")
        return

    if not BACKUP.exists():
        shutil.copy2(TESTSET, BACKUP)
        print(f"backed up to {BACKUP.name}")

    TESTSET.write_text(
        "\n".join(json.dumps(r, ensure_ascii=False) for r in rows) + "\n", encoding="utf-8")
    print(f"wrote {TESTSET.name}: {changed} references, {gold_changed} gold labels changed")
    print("next: python eval/rejudge_references.py")


if __name__ == "__main__":
    main()
