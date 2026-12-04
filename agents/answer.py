"""Answer Agent — write a grounded answer with citations.

Rules baked in:
  * Only use the retrieved chunks and the tool result. Never bring outside facts.
  * If there is no evidence, say so plainly. That refusal is graded.
  * Cite as [Source, p.N].
"""
from __future__ import annotations

import config
import llm
from state import CampusState

ANSWER_SYSTEM = """You are a university campus assistant. Answer the student's question
using ONLY the evidence below. Do not use outside knowledge.

Cite documentary claims inline as [Source, p.N], where Source and N come from the
evidence block.

If the evidence contains a [Tool: ...] block, a calculator has already produced the
answer. Report that value in one short sentence that names what it is ("Your GPA is
3.13."), and do not refuse: a tool result is evidence, and arithmetic needs no
citation. A question like "calculate my GPA" is answered by the number in that block
and by nothing else.

If the evidence contains neither a document nor a tool result, reply exactly:
"I don't have enough information in the available university documents to answer that."
Do not guess. Keep the answer under 150 words."""


def _format_evidence(state: CampusState) -> tuple[str, list[str]]:
    blocks: list[str] = []
    citations: list[str] = []

    for c in state.get("chunks") or []:
        source = c.get("source", "unknown")
        page = c.get("page")
        label = f"[{source}, p.{page}]" if page is not None else f"[{source}]"
        blocks.append(f"{label}\n{c.get('text', '')}")
        if label not in citations:
            citations.append(label)

    tool = state.get("tool_result")
    if tool and tool.get("ok"):
        blocks.append(f"[Tool: {state.get('tool_name')}]\n{tool.get('explain', '')} -> {tool.get('value')}")

    return "\n\n---\n\n".join(blocks), citations


def _is_refusal(text: str) -> bool:
    t = (text or "").lower()
    return ("don't have enough information" in t
            or "do not have enough information" in t)


def _tool_answer(state: CampusState) -> str | None:
    """The answer a successful tool call already determined, or None.

    A tool route is a calculation, not a retrieval: the value is the answer, and
    it must be reported even though there are no chunks to cite.
    """
    tool = state.get("tool_result") or {}
    if not tool.get("ok"):
        return None
    value = tool.get("value")
    explain = " ".join(str(tool.get("explain") or "").split())
    return f"{explain} = {value}." if explain else f"The result is {value}."


def _finalize(text: str, state: CampusState) -> str:
    """Do not let the model refuse a question a tool has already answered."""
    if _is_refusal(text):
        return _tool_answer(state) or text
    return text


def _extractive_fallback(state: CampusState, citations: list[str]) -> str:
    """Offline answer: quote the best chunk. Used only when no API key is set.

    This keeps the graph and the evaluation harness runnable before the key
    exists. It is NOT the system — the LLM answer path replaces it.
    """
    chunks = state.get("chunks") or []
    if not chunks:
        # A tool route carries its evidence in the tool result, not in chunks.
        return (_tool_answer(state)
                or "I don't have enough information in the available university documents "
                   "to answer that.")

    best = chunks[0]
    body = " ".join(best.get("text", "").split())
    if len(body) > 420:
        body = body[:420].rsplit(" ", 1)[0] + "..."
    label = citations[0] if citations else ""
    return f"{body} {label}".strip()


def answer_node(state: CampusState) -> dict:
    evidence, citations = _format_evidence(state)

    if not evidence:
        return {
            "answer": "I don't have enough information in the available university "
                      "documents to answer that.",
            "citations": [],
            "trace": state.get("trace", []) + ["answer -> no evidence, refused"],
        }

    if not llm.is_available():
        llm.warn_offline()
        return {
            "answer": _extractive_fallback(state, citations),
            "citations": citations,
            "trace": state.get("trace", []) + ["answer -> offline extractive fallback"],
        }

    user = f"Question: {state.get('query','')}\n\nEvidence:\n{evidence}"

    # Feed the verifier's complaint back in on a retry.
    if state.get("retries", 0) > 0:
        user += ("\n\nIMPORTANT: a previous attempt was rejected as unsupported by the "
                 "evidence. Use only what the evidence states.")

    raw = llm.chat(ANSWER_SYSTEM, user, temperature=0.0)
    text = _finalize(raw, state)
    note = f"answer -> {len(text)} chars, attempt {state.get('retries', 0) + 1}"
    if text != raw:
        note += ", tool result substituted for a refusal"
    return {
        "answer": text,
        "citations": citations,
        "trace": state.get("trace", []) + [note],
    }
