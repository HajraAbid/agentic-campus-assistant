"""Report per-model rate limits from the response headers.

The free tier enforces tokens-per-minute quotas that differ per model. A model
that looks fine on a single call can 429 on every second call at the default
max_tokens, which is exactly what happened here.

    python scripts/probe_limits.py
"""
from __future__ import annotations

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

import config  # noqa: E402
from groq import Groq  # noqa: E402

CANDIDATES = ["qwen/qwen3.8-27b", "openai/gpt-oss-20b", "openai/gpt-oss-120b", "allam-2-7b"]


def main() -> None:
    client = Groq(api_key=config.GROQ_API_KEY, max_retries=0)
    for model in CANDIDATES:
        try:
            resp = client.chat.completions.with_raw_response.create(
                model=model,
                messages=[{"role": "user", "content": "hi"}],
                max_tokens=16,
                temperature=0,
            )
            h = resp.headers
            print(f"{model:24} "
                  f"req/min={h.get('x-ratelimit-limit-requests', '?'):>6}  "
                  f"tok/min={h.get('x-ratelimit-limit-tokens', '?'):>8}  "
                  f"left/min={h.get('x-ratelimit-remaining-tokens', '?'):>8}  "
                  f"day_left={h.get('x-ratelimit-remaining-tokens-day', h.get('x-ratelimit-remaining-tokens_2', '?')):>8}  "
                  f"day_limit={h.get('x-ratelimit-limit-tokens_day', '?'):>8}")
        except Exception as exc:  # noqa: BLE001
            print(f"{model:24} FAILED: {type(exc).__name__}: {str(exc)[:100]}")


if __name__ == "__main__":
    main()
