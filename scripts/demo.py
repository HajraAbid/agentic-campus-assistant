"""Live demonstration — drive the pipeline from the terminal during the viva.

This is the presentation. There is no slide deck: you run the system in front of
the panel and narrate what each agent does.

    python scripts/demo.py                  # scripted tour of all four routes
    python scripts/demo.py --step           # same, paused between questions
    python scripts/demo.py "your question"  # one live question of your own

Every block printed below comes from the real graph state — nothing is mocked.
"""
from __future__ import annotations

import argparse
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

import config  # noqa: E402
import llm  # noqa: E402
from graph import run_pipeline  # noqa: E402
from retrieval import index  # noqa: E402

# ANSI — works in Windows Terminal and PowerShell 7; harmless elsewhere
B = "\033[1m"
DIM = "\033[2m"
CY = "\033[36m"
GR = "\033[32m"
YE = "\033[33m"
RE = "\033[31m"
MA = "\033[35m"
RST = "\033[0m"

RULE = "─" * 78

SCRIPTED = [
    ("Document lookup — the retrieval path",
     "What is the minimum attendance required to sit the final exam?"),
    ("Document lookup — a numeric policy question",
     "How much of my fee is refunded if I withdraw in the second week?"),
    ("Pure computation — the tool path",
     "Calculate my GPA: A in 3 credit hours, B+ in 4 credit hours, C in 3 credit hours."),
    ("Pure computation — date arithmetic",
     "How many days are between 1 September 2026 and 21 December 2026?"),
    ("Outside the corpus — the refusal path",
     "What is the capital of France?"),
    ("Documents plus a calculation — the both path",
     "What attendance percentage is required for a course, and how many days are "
     "there between 1 September 2026 and 21 December 2026?"),
]


def section(label: str, colour: str = CY) -> None:
    print(f"\n{colour}{B}{label}{RST}")


def show(query: str, title: str | None = None) -> dict:
    print(f"\n{RULE}")
    if title:
        print(f"{DIM}{title}{RST}")
    print(f"{B}STUDENT:{RST} {query}")
    print(RULE)

    out = run_pipeline(query, mode="v3_full")

    route = out.get("route")
    route_col = {"docs": CY, "tool": MA, "both": YE, "out_of_scope": RE}.get(route or "", CY)
    print(f"  {B}router{RST}      → {route_col}{B}{route}{RST}")

    chunks = out.get("chunks") or []
    if chunks:
        print(f"  {B}retrieval{RST}   → {len(chunks)} chunks  {DIM}({index.backend_name()}){RST}")
        for c in chunks[:3]:
            score = c.get("score")
            score_s = f"{score:.3f}" if isinstance(score, float) else "—"
            snippet = " ".join(c.get("text", "").split())[:64]
            print(f"  {DIM}              [{c.get('source')}] {score_s}  {snippet}…{RST}")

    tool = out.get("tool_result")
    if tool:
        mark = GR if tool.get("ok") else RE
        print(f"  {B}tool{RST}        → {mark}{tool.get('explain')}{RST}")

    print(f"\n  {B}answer{RST}")
    for line in (out.get("answer") or "").split("\n"):
        print(f"    {line}")

    grounded = out.get("grounded")
    g_col = GR if grounded else YE
    print(f"\n  {B}verifier{RST}    → {g_col}grounded={grounded}{RST}   "
          f"retries={out.get('retries', 0)}")
    cites = out.get("citations") or []
    if cites:
        print(f"  {B}citations{RST}   → {', '.join(cites[:4])}")
    print(RULE)
    return out


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("query", nargs="*", help="a question of your own")
    ap.add_argument("--step", action="store_true", help="pause between questions")
    ap.add_argument("--only", help="run just these question numbers, e.g. --only 3,4,5")
    args = ap.parse_args()

    only = None
    if args.only:
        try:
            only = {int(x) for x in args.only.replace(" ", "").split(",") if x}
        except ValueError:
            raise SystemExit(f"--only wants question numbers, got {args.only!r}")

    print(f"{B}Group 1 — Agentic Campus Assistant{RST}")
    print(f"{DIM}LangGraph · FAISS + {config.EMBED_MODEL} · top-{config.TOP_K} · "
          f"retry cap {config.MAX_RETRIES}{RST}")

    if not llm.is_available():
        print(f"\n{RE}{B}No GROQ_API_KEY set.{RST} The pipeline will run but the router "
              f"always returns 'docs'\nand tools never fire. Add the key to .env before presenting.")

    if args.query:
        show(" ".join(args.query))
        return

    shown = 0
    for i, (title, query) in enumerate(SCRIPTED, start=1):
        if only and i not in only:
            continue
        if args.step and shown:
            if input(f"\n{DIM}[enter] for the next question, q to stop{RST} ").strip().lower() == "q":
                break
        show(query, f"{i}. {title}")
        shown += 1

    print(f"\n{DIM}Run `python scripts/demo.py \"your own question\"` for anything else.{RST}")


if __name__ == "__main__":
    main()
