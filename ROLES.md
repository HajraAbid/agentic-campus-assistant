# Group roles

**Group 1 — Agentic Campus Assistant**
**MSDS Natural Language Processing, Fall 2026**

Every member owns one end-to-end area: the code, the evaluation of that code,
and the section of the report that describes it. Nothing is owned jointly,
because joint ownership is how a component ends up untested the night before
submission.

| Member | Roll | Role | Owns |
|---|---|---|---|
| **Hajra Abid** | 26L-8019 | Group lead; pipeline architect | LangGraph state graph and retry bound; integration; architecture figure; report assembly and submission packaging |
| **Ayesha Kanwal** | 26L-8016 | Routing and tools lead | Router agent and prompts; tool agent; GPA/CGPA and date calculators; unit tests |
| **Laiba Azeem** | 26L-8034 | Data and retrieval lead | Corpus collection and PDF section splitting; chunking and embedding; FAISS / BM25 index; retrieval agent and query rewriting |
| **Horiya** | 26L-8035 | Generation, verification and evaluation lead | Answer and verifier agents; thirty-question test set and gold labels; judge harness; three-way baseline runner; figures; manual verification |

## Why divided this way

The four areas match the four claims the report makes — that the graph routes
correctly, that retrieval finds the right document, that the tools are arithmetic
rather than the model, and that the whole thing is measurably better than its
baselines. Each claim has exactly one person who can defend it.

The split also follows the dependency order of the work. Retrieval could be
built and tested before any API key existed, so it started first. Tools and the
router were testable offline and came next. Evaluation had to wait for all
three, and the report had to wait for the evaluation.

## Shared responsibilities

These are not assigned to one person because the brief requires all four:

- **Contribution statements** — each member writes their own in their own words.
  Drafts are in the report; rewrite yours so you can defend it.
- **Manual verification** — the brief requires ten answers checked by hand. The
  ten are verified and recorded in `eval/manual_verification.csv`; the worksheet
  in `report/VERIFICATION_SHEET.md` carries each verdict and the rule or page it
  was checked against. Every member should be able to walk the lecturer through
  at least two of them, opening the PDF live.
- **Presentation** — every member presents their own area from the running code.
  See `PRESENTATION.md` for the order and timings.

## Handover points

| From | To | Artefact |
|---|---|---|
| Laiba | Hajra | `data/index/` — chunks plus FAISS index; chunk `source` field used for citations |
| Ayesha | Hajra | `tools/` and `agents/tool_agent.py` — structured result objects, never raising |
| Hajra | Horiya | `graph.py` — `run_pipeline(query, mode)` is the single entry point all three baselines call |
| Horiya | Hajra | `eval/results.csv` and `eval/judged.csv` — the report reads these at build time and types nothing by hand |

Ownership is recorded in `ROLES.md`, in Table IV of the report, and in the
Contribution Statements. It is deliberately **not** in the source files: owner
comments in a shared codebase read as permission markings and invite a marker to
ask why a file belongs to one person.

## If something is late

Nothing below can be faked, so escalate rather than improvise:

1. **Pipeline not running** → Hajra, immediately.
2. **Index missing or stale** → rebuild with `python retrieval/build_index.py`;
   BM25 fallback works with `RETRIEVER=bm25` if FAISS is unavailable.
3. **API quota exhausted** → results already on disk stand; do not re-run the
   full evaluation for a cosmetic change.
4. **Report will not build** → `eval/results.csv` and `eval/judged.csv` are the
   only inputs; if either is missing the report cannot be generated.
