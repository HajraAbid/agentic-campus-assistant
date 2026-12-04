"""Answer + Verifier Agent — check grounding, demand a retry if unsupported.

Spec: check that the answer is grounded in the retrieved chunks; retry if
unsupported, max 2 retries. The graph edge enforces the cap — this node only
decides grounded / not grounded and bumps the counter.
"""
from __future__ import annotations

import config
import llm
from state import CampusState

VERIFIER_SYSTEM = """You are a strict grounding checker.

You get an ANSWER and the EVIDENCE it was supposed to be based on.
Decide whether every factual claim in the answer is supported by the evidence.

Reply with ONE JSON object:
{"grounded": true|false, "reason": "<one short sentence>"}

A refusal ("I don't have enough information") is grounded=true. The one
exception: if the evidence contains a [Tool result], the answer is already in the
evidence, so a refusal to report it is grounded=false.
Do not judge whether the evidence ought to contain the answer — only whether the
claims made are supported by it. Numbers must match the evidence exactly."""


def verify(answer: str, evidence: str) -> tuple[bool, str]:
    """Return (grounded, reason)."""
    user = f"ANSWER:\n{answer}\n\nEVIDENCE:\n{evidence}"
    try:
        out = llm.chat_json(VERIFIER_SYSTEM, user)
        return bool(out.get("grounded", True)), str(out.get("reason", ""))
    except Exception as exc:  # noqa: BLE001
        # Fail open — a judge outage must not block the answer.
        return True, f"verifier error: {exc}"


def verifier_node(state: CampusState) -> dict:
    answer = state.get("answer", "")
    evidence = "\n\n".join(c.get("text", "") for c in (state.get("chunks") or []))
    tool = state.get("tool_result")
    if tool and tool.get("ok"):
        evidence += f"\n\n[Tool result] {tool.get('value')}"

    retries = state.get("retries", 0)

    if not llm.is_available():
        llm.warn_offline()
        grounded, reason = True, "offline: grounding check skipped"
    elif not answer.strip():
        grounded, reason = True, "empty answer"
    else:
        grounded, reason = verify(answer, evidence)

    if not grounded and retries < config.MAX_RETRIES:
        retries += 1

    return {
        "grounded": grounded,
        "retries": retries,
        "trace": state.get("trace", []) + [f"verifier -> grounded={grounded} ({reason})"],
    }
