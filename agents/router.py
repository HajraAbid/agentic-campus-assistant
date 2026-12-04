"""Router Agent — decide what a query needs.

Classifies into exactly one of: docs | tool | both | out_of_scope

  docs          policy / calendar / catalog / fee *information* questions
  tool          pure computation: "my GPA with these courses", "days until finals"
  both          needs a lookup AND arithmetic
  out_of_scope  unrelated to campus: weather, sports, general trivia

`out_of_scope` matters — 4 of the 30 test questions are out-of-scope and the
pass condition is a clean refusal, not an answer. The system prompt leans
towards refusing rather than guessing.
"""
from __future__ import annotations

import llm
from state import CampusState

ROUTE_SYSTEM = """You route student questions for a university campus assistant.
Reply with ONE JSON object: {"route": "<docs|tool|both|out_of_scope>", "why": "<8 words max>"}

Definitions:
- docs: answerable from university documents (policies, fees, catalog, calendar).
- tool: needs the GPA calculator or date calculator, AND no document lookup.
- both: needs a document lookup AND a calculation together.
- out_of_scope: not about this university at all.

If a question is even slightly outside university policy, fees, courses or the
academic calendar, choose out_of_scope. Refusing is better than inventing.

Examples:
"what is the minimum attendance required" -> docs
"calculate my GPA: A in 3 credits, B+ in 4 credits" -> tool
"how many days from today until the final exam" -> both
"what is the capital of France" -> out_of_scope
"what is the weather in Lahore" -> out_of_scope
"who won the world cup" -> out_of_scope
"""

VALID = {"docs", "tool", "both", "out_of_scope"}


def route(query: str) -> str:
    """Classify a query. Returns one of the four route names.

    Fails safe to "docs": a mis-route to docs produces a refusal from the
    answer agent if nothing is retrieved, which is the safe failure.
    """
    try:
        out = llm.chat_json(ROUTE_SYSTEM, query, temperature=0.0)
        value = str(out.get("route", "")).strip().lower()
        return value if value in VALID else "docs"
    except Exception:  # noqa: BLE001 - routing must never crash the graph
        return "docs"


def route_node(state: CampusState) -> dict:
    q = state.get("query", "")
    r = route(q)
    return {
        "route": r,
        "search_query": q,  # retrieval rewrites it properly
        "trace": state.get("trace", []) + [f"router -> {r}"],
    }
