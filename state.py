"""Shared LangGraph state.

FROZEN AS OF THU 3 DEC 19:45. Do not change a field name without telling the
whole group — every agent reads and writes this dict.
"""
from __future__ import annotations

from typing import Any, Dict, List, Literal, Optional, TypedDict

Route = Literal["docs", "tool", "both", "out_of_scope"]


class CampusState(TypedDict, total=False):
    # input
    query: str

    # routing
    route: Route

    # retrieval
    search_query: str
    chunks: List[Dict[str, Any]]  # [{text, source, page, chunk_id, score}]

    # tools
    tool_name: Optional[str]      # "gpa" | "date" | None
    tool_args: Dict[str, Any]
    tool_result: Optional[Dict[str, Any]]  # {"ok": bool, "value": Any, "explain": str}

    # output
    answer: str
    citations: List[str]

    # verification
    grounded: bool
    retries: int  # hard cap is config.MAX_RETRIES (2)

    # debugging — printed in the trace, quoted in the report's failure analysis
    trace: List[str]


def new_state(query: str) -> CampusState:
    """Canonical initial state. Use this instead of hand-building dicts."""
    return CampusState(
        query=query,
        route="docs",
        search_query=query,
        chunks=[],
        tool_name=None,
        tool_args={},
        tool_result=None,
        answer="",
        citations=[],
        grounded=False,
        retries=0,
        trace=[],
    )
