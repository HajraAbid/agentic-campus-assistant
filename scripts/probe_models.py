"""Probe available Groq models for JSON reliability and latency.

Run once when setting up a new key; not part of the pipeline.

    python scripts/probe_models.py
"""
from __future__ import annotations

import sys
import time
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

import config  # noqa: E402
from groq import Groq  # noqa: E402

SYS = 'Reply with ONE JSON object: {"route": "<docs|tool|both|out_of_scope>"}'

CASES = [
    "what is the minimum attendance required",
    "calculate my GPA: A in 3 credits, B+ in 4 credits",
    "what is the capital of France",
]

CANDIDATES = ["qwen/qwen3.8-27b", "openai/gpt-oss-20b", "openai/gpt-oss-120b"]


def main() -> None:
    client = Groq(api_key=config.GROQ_API_KEY)
    for model in CANDIDATES:
        print(f"\n=== {model} ===")
        for q in CASES:
            t0 = time.time()
            try:
                r = client.chat.completions.create(
                    model=model,
                    messages=[{"role": "system", "content": SYS},
                              {"role": "user", "content": q}],
                    max_tokens=300, temperature=0,
                )
                txt = (r.choices[0].message.content or "").strip()
                print(f"  {time.time()-t0:4.1f}s  {txt[:70]!r}")
            except Exception as exc:  # noqa: BLE001
                print(f"  FAILED {type(exc).__name__}: {str(exc)[:90]}")


if __name__ == "__main__":
    main()
