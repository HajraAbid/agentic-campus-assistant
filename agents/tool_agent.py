"""Tool Agent — pick a tool, parse its arguments, call it.

Tools available:
  gpa   -> tools/gpa.py    (compute_gpa, compute_cgpa)
  date  -> tools/date.py   (days_between, add_days)
"""
from __future__ import annotations

import llm
from state import CampusState
from tools.date import add_days, days_between
from tools.gpa import compute_cgpa, compute_gpa

TOOLS = {
    "gpa": {"compute_gpa": compute_gpa, "compute_cgpa": compute_cgpa},
    "date": {"days_between": days_between, "add_days": add_days},
}

SELECT_SYSTEM = """You choose a tool for a student query.
Reply with ONE JSON object:
{"tool": "gpa"|"date"|null, "action": "<function>", "args": {...}}

gpa.compute_gpa   args: {"courses": [{"course":"CS101","credit_hours":3,"grade":"A"}]}
                  grades are A+, A, A-, B+, B, B-, C+, C, C-, D+, D, F
gpa.compute_cgpa  args: {"semesters": [{"gpa":3.4,"credit_hours":18}]}
date.days_between args: {"start":"YYYY-MM-DD","end":"YYYY-MM-DD"}
date.add_days     args: {"start":"YYYY-MM-DD","days":30}

Today's date is 2026-12-03. Resolve relative dates against it.
If no tool fits, return {"tool": null}.
"""


def call_tool(name: str, action: str, args: dict) -> dict:
    """Dispatch to a calculator. Always returns {"ok", "value", "explain"}."""
    # The model often names the action fully qualified ("date.days_between")
    # even though the prompt asks for the bare function name. Accept both —
    # otherwise a correctly parsed call is rejected at lookup time and the
    # student gets a refusal instead of an answer.
    action = (action or "").split(".")[-1].strip()
    try:
        fn = TOOLS.get(name, {}).get(action)
        if fn is None:
            return {"ok": False, "value": None, "explain": f"unknown tool {name}.{action}"}
        return fn(**args)
    except Exception as exc:  # noqa: BLE001 - tools must never crash the graph
        return {"ok": False, "value": None, "explain": f"{type(exc).__name__}: {exc}"}


def choose_tool(query: str) -> dict:
    """Ask the LLM which tool to use. Returns {"tool","action","args"}."""
    try:
        out = llm.chat_json(SELECT_SYSTEM, query, temperature=0.0)
    except Exception:  # noqa: BLE001
        return {"tool": None, "action": None, "args": {}}

    name = out.get("tool")
    if name not in TOOLS:
        return {"tool": None, "action": None, "args": {}}
    return {
        "tool": name,
        "action": out.get("action"),
        "args": out.get("args") or {},
    }


def tool_node(state: CampusState) -> dict:
    q = state.get("query", "")
    choice = choose_tool(q)
    name, action, args = choice.get("tool"), choice.get("action"), choice.get("args") or {}

    if not name:
        return {"trace": state.get("trace", []) + ["tool -> none selected"]}

    result = call_tool(name, action, args)
    return {
        "tool_name": name,
        "tool_args": args,
        "tool_result": result,
        "trace": state.get("trace", []) + [f"tool -> {name}.{action} ok={result['ok']}"],
    }
