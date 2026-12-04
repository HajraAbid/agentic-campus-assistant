"""Regression tests for the tool-route answer path.

A live query — "Calculate my GPA: A in 3 credits, B+ in 4 credits, C in 3 credits" —
routed correctly, called the calculator successfully, and then answered with the
refusal. The answer prompt was written for documents only, so a tool-only route
looked like an empty evidence set; the verifier then accepted the refusal as a
"hedged" statement and the loop never fired. These tests pin the fix.

    python -m pytest tests/ -q
"""
from __future__ import annotations

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from agents.answer import (  # noqa: E402
    _extractive_fallback,
    _finalize,
    _is_refusal,
    _tool_answer,
)

REFUSAL = ("I don't have enough information in the available university documents "
           "to answer that.")

GPA_STATE = {
    "query": "Calculate my GPA: A in 3 credits, B+ in 4 credits, C in 3 credits",
    "chunks": [],
    "citations": [],
    "tool_name": "gpa",
    "tool_result": {"ok": True, "value": 3.13,
                    "explain": "GPA over 10 credit hours"},
}


def test_tool_answer_reports_the_value() -> None:
    text = _tool_answer(GPA_STATE)
    assert text is not None and "3.13" in text


def test_tool_answer_is_none_when_call_failed() -> None:
    state = {**GPA_STATE, "tool_result": {"ok": False, "value": None, "explain": "bad grade"}}
    assert _tool_answer(state) is None


def test_refusal_detector_matches_both_apostrophes() -> None:
    assert _is_refusal(REFUSAL)
    assert _is_refusal("I do not have enough information to answer that.")


def test_finalize_replaces_a_refusal_when_the_tool_succeeded() -> None:
    # This is the exact live failure: route=tool, ok=True, answer=refusal.
    text = _finalize(REFUSAL, GPA_STATE)
    assert "3.13" in text
    assert not _is_refusal(text)


def test_finalize_keeps_a_refusal_when_no_tool_ran() -> None:
    state = {"query": "what is the weather", "chunks": [], "citations": []}
    assert _finalize(REFUSAL, state) == REFUSAL


def test_offline_fallback_uses_the_tool_result() -> None:
    # No chunks and no API: the tool route must still produce the number.
    text = _extractive_fallback(GPA_STATE, [])
    assert "3.13" in text


def test_offline_fallback_still_refuses_with_no_evidence() -> None:
    text = _extractive_fallback({"chunks": [], "tool_result": {}}, [])
    assert _is_refusal(text)
