"""Thin Groq wrapper. Everyone uses this — do not call the API directly.

Keeps one place to change model / temperature / retry behaviour.
"""
from __future__ import annotations

import os

import config

_client = None

_OFFLINE_WARNED = False


def is_available() -> bool:
    """True when an API key is configured.

    Callers use this to fall back to deterministic behaviour instead of raising,
    so the pipeline stays runnable (and the eval harness stays testable) before
    anyone has pasted a key in.
    """
    return bool(config.GROQ_API_KEY)


def warn_offline() -> None:
    global _OFFLINE_WARNED
    if not _OFFLINE_WARNED:
        print("⚠️  GROQ_API_KEY not set — running in offline mode "
              "(deterministic fallbacks, no LLM calls).")
        _OFFLINE_WARNED = True


def _get_client():
    global _client
    if _client is None:
        from groq import Groq

        if not config.GROQ_API_KEY:
            raise RuntimeError(
                "GROQ_API_KEY is not set. Copy .env.example to .env and paste your key."
            )
        _client = Groq(api_key=config.GROQ_API_KEY)
    return _client


# The free tier enforces an output-tokens-per-minute ceiling (1000 on the models
# we use). A request whose max_tokens exceeds it is rejected outright with 429
# rather than being truncated, so the client must never ask for more than this.
MAX_OUTPUT_TOKENS = 900


def chat(system: str, user: str, temperature: float = 0.0, max_tokens: int = 400,
         attempts: int = 5) -> str:
    """Single-turn completion. Returns plain text.

    Retries with exponential backoff on 429 so a rate-limited run degrades in
    speed rather than in correctness.
    """
    import time

    max_tokens = min(max_tokens, MAX_OUTPUT_TOKENS)
    last: Exception | None = None

    # gpt-oss models spend their output budget on an internal reasoning trace
    # before emitting anything; with a modest max_tokens the visible answer is
    # truncated to a word or two. Low reasoning effort leaves room for content.
    extra: dict = {}
    if "gpt-oss" in config.LLM_MODEL.lower():
        extra["reasoning_effort"] = os.getenv("REASONING_EFFORT", "low")

    for attempt in range(attempts):
        try:
            resp = _get_client().chat.completions.create(
                model=config.LLM_MODEL,
                messages=[
                    {"role": "system", "content": system},
                    {"role": "user", "content": user},
                ],
                temperature=temperature,
                max_tokens=max_tokens,
                **extra,
            )
            return (resp.choices[0].message.content or "").strip()
        except Exception as exc:  # noqa: BLE001
            last = exc
            if "429" not in str(exc) and "rate" not in str(exc).lower():
                raise
            if attempt == attempts - 1:
                break
            time.sleep(min(3 * (2 ** attempt), 30))

    raise last if last else RuntimeError("llm.chat failed")


def chat_json(system: str, user: str, temperature: float = 0.0, max_tokens: int = 250) -> dict:
    """Same, but parses a JSON object out of the reply. Use for router/verifier."""
    import json
    import re

    text = chat(system, user, temperature=temperature, max_tokens=max_tokens)
    match = re.search(r"\{.*\}", text, re.DOTALL)
    if not match:
        raise ValueError(f"Model did not return JSON. Got: {text[:300]}")
    return json.loads(match.group(0))
