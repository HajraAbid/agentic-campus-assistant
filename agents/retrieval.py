"""Retrieval Agent — rewrite the query, then pull the top-k chunks.

Spec requirement: rewrite the user query into a search query, retrieve top 3-5.
"""
from __future__ import annotations

import config
from retrieval import index
from state import CampusState

REWRITE_SYSTEM = """Rewrite the student's question into a short keyword-rich search
query for a university document index. Keep names, dates and numbers.
Reply with the search query only, no explanation."""


def rewrite_query(query: str) -> str:
    """Turn a conversational question into a better retrieval query.

    Falls back to the original query whenever the LLM is unavailable, so the
    pipeline still runs offline.
    """
    try:
        import llm

        rewritten = llm.chat(REWRITE_SYSTEM, query, max_tokens=64).strip()
        return rewritten or query
    except Exception:  # noqa: BLE001 - never let a rewrite failure break retrieval
        return query


def retrieve(search_query: str, k: int | None = None) -> list[dict]:
    """Search the vector index.

    Returns: [{"text": str, "source": str, "page": int|None,
               "chunk_id": str, "score": float}, ...]
    """
    try:
        return index.search(search_query, k=k or config.TOP_K)
    except FileNotFoundError:
        return []  # index not built yet — pipeline still runs, answers refuse


def retrieval_node(state: CampusState) -> dict:
    q = state.get("query", "")
    search_query = rewrite_query(q)
    chunks = retrieve(search_query, k=config.TOP_K)
    return {
        "search_query": search_query,
        "chunks": chunks,
        "trace": state.get("trace", []) + [
            f"retrieval -> {len(chunks)} chunks ({index.backend_name()})"
        ],
    }
