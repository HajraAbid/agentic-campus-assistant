"""The LangGraph pipeline — the deliverable.

    router ──docs──▶ retrieval ──┬──────────────────▶ answer ──▶ verifier ──┬─▶ END
           ──tool──▶ tool ───────┘                                        │
           ──both──▶ retrieval ──▶ tool ──────────────────────────────────┤
           ──out_of_scope──▶ refusal ──────────────────────────────────────┴─ retry ─▶ answer

Run:
    python graph.py "what is the minimum attendance requirement?"
"""
from __future__ import annotations

import json
import sys

from langgraph.graph import END, StateGraph

import config
import llm
from agents.answer import answer_node
from agents.retrieval import retrieve, retrieval_node
from agents.router import route_node
from agents.tool_agent import tool_node
from agents.verifier import verifier_node
from state import CampusState, new_state

REFUSAL = ("I don't have enough information in the available university documents "
           "to answer that. Try asking about academic policies, fees, course "
           "catalogues, or the academic calendar.")


# ------------------------------------------------------------------------------
# nodes that live in this file
# ------------------------------------------------------------------------------
def out_of_scope_node(state: CampusState) -> dict:
    return {
        "answer": REFUSAL,
        "citations": [],
        "grounded": True,
        "trace": state.get("trace", []) + ["out_of_scope -> refused"],
    }


def after_router(state: CampusState) -> str:
    return state.get("route", "docs")


def after_retrieval(state: CampusState) -> str:
    # "both" means documents AND a calculation
    return "tool" if state.get("route") == "both" else "answer"


def after_verify(state: CampusState) -> str:
    if state.get("grounded"):
        return "done"
    if state.get("retries", 0) >= config.MAX_RETRIES:
        return "done"  # give back the best attempt; log the failure for the report
    return "retry"


# ------------------------------------------------------------------------------
# graph assembly
# ------------------------------------------------------------------------------
_GRAPH = None


def build_graph():
    g = StateGraph(CampusState)

    g.add_node("router", route_node)
    g.add_node("retrieval", retrieval_node)
    g.add_node("tool", tool_node)
    g.add_node("out_of_scope", out_of_scope_node)
    g.add_node("answer", answer_node)
    g.add_node("verifier", verifier_node)

    g.set_entry_point("router")

    g.add_conditional_edges("router", after_router, {
        "docs": "retrieval",
        "tool": "tool",
        "both": "retrieval",
        "out_of_scope": "out_of_scope",
    })
    g.add_conditional_edges("retrieval", after_retrieval, {
        "tool": "tool",
        "answer": "answer",
    })
    g.add_edge("tool", "answer")
    g.add_edge("out_of_scope", END)
    g.add_edge("answer", "verifier")
    g.add_conditional_edges("verifier", after_verify, {
        "done": END,
        "retry": "answer",
    })

    return g.compile()


def get_graph():
    global _GRAPH
    if _GRAPH is None:
        _GRAPH = build_graph()
    return _GRAPH


# ------------------------------------------------------------------------------
# entry point used by the evaluation harness (Horiya imports this)
# ------------------------------------------------------------------------------
def run_pipeline(query: str, mode: str = "v3_full") -> dict:
    """Run one query.

    mode:
      "v1_llm_only"  baseline — no retrieval, no tools, no verifier
      "v2_rag_only"  baseline — retrieval, no tools, no verifier
      "v3_full"      the actual system
    """
    if mode in ("v1_llm_only", "v2_rag_only") and not llm.is_available():
        # Baselines are pure LLM calls; there is no honest offline substitute.
        raise RuntimeError("baseline requires GROQ_API_KEY")

    if mode == "v1_llm_only":
        text = llm.chat(
            "You are a university campus assistant. Answer the student's question.",
            query,
        )
        return {"query": query, "mode": mode, "answer": text,
                "citations": [], "route": None, "chunks": [], "grounded": None}

    if mode == "v2_rag_only":
        chunks = retrieve(query, k=config.TOP_K)
        evidence = "\n\n".join(c.get("text", "") for c in chunks)
        text = llm.chat(
            "Answer using ONLY the context below. If it is not there, say you don't know.",
            f"Context:\n{evidence}\n\nQuestion: {query}",
        )
        return {"query": query, "mode": mode, "answer": text,
                "citations": [c.get("chunk_id") for c in chunks],
                "route": None, "chunks": chunks, "grounded": None}

    if mode != "v3_full":
        raise ValueError(f"unknown mode {mode!r}")

    result = get_graph().invoke(new_state(query))
    return {
        "query": query,
        "mode": mode,
        "answer": result.get("answer", ""),
        "citations": result.get("citations", []),
        "route": result.get("route"),
        "chunks": result.get("chunks", []),
        "grounded": result.get("grounded"),
        "retries": result.get("retries", 0),
        "tool_result": result.get("tool_result"),
        "trace": result.get("trace", []),
    }


def main() -> None:
    query = " ".join(sys.argv[1:]).strip() or "what is the minimum attendance requirement?"
    print(f"QUERY: {query}\n")
    out = run_pipeline(query)
    print(f"ROUTE : {out['route']}")
    print(f"CITES : {out['citations']}")
    print(f"RETRY : {out['retries']}  grounded={out['grounded']}\n")
    print(f"ANSWER:\n{out['answer']}\n")
    print("TRACE:")
    for step in out["trace"]:
        print(f"  - {step}")


if __name__ == "__main__":
    main()
