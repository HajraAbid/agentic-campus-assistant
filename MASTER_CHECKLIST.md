# MASTER REQUIREMENT CHECKLIST

**Project:** Group 1 — Agentic Campus Assistant
**Source of truth:** `Group Assignmnet.pdf`, pages 1–2 (general instructions + Group 1 brief)
**Deadline:** Sunday 6 December 2026, 23:59
**Last audited:** Thu 3 Dec 2026, 22:15

Status labels: `COMPLETED AND VERIFIED` · `COMPLETED BUT NOT VERIFIED` ·
`IN PROGRESS` · `PENDING` · `BLOCKED`

---

## A. General submission requirements (page 1)

| # | Requirement (verbatim) | Owner | Status | Evidence | Remaining action |
|---|---|---|---|---|---|
| A1 | "Each group must build a working system and submit a report (4–6 pages, IEEE format)." | All | IN PROGRESS | pipeline runs; report skeleton only | finish report body |
| A2 | "Code + report submitted as a single ZIP file." | Hajra | PENDING | no ZIP yet | build at Phase 6 |
| A3 | "Write all names and roll numbers in the report." | Hajra | BLOCKED | names known, **roll numbers unknown** | need roll numbers from team |
| A4 | "Each member must include a contribution statement in the report." | Each | PENDING | 4 templates in REPORT.md | each writes own |
| A5 | "Use only free/open-source resources: Groq, Gemini, Together.ai, Ollama, HuggingFace." | All | COMPLETED AND VERIFIED | Groq API, all-MiniLM-L6-v2 (HF), FAISS — all free | — |
| A6 | "AI coding assistants may be used for debugging, but code you cannot explain counts as plagiarism." | All | PENDING | — | each member must read and defend own files |
| A7 | "Plagiarism or inter-group collusion results in zero marks." | All | COMPLETED AND VERIFIED | no external code copied; no inter-group contact | — |
| A8 | "All projects will be presented in the last classes of the semester makeup week (15–20 min per group)." | All | PENDING | no deck | build at Phase 6 |

## B. Marks distribution (page 1)

| # | Component | Marks | Status | Notes |
|---|---|---|---|---|
| B1 | Working implementation + report | 50 | IN PROGRESS | implementation ~85%, report ~20% |
| B2 | Evaluation / results against baseline | 20 | IN PROGRESS | harness built; baselines runnable; **judge blocked on API key** |
| B3 | Project presentation | 30 | PENDING | not started |

## C. Group 1 specific requirements (page 2)

### C1. Objectives

| # | Requirement (verbatim) | Owner | Status | Evidence | Remaining action |
|---|---|---|---|---|---|
| C1.1 | "Collect and index at least 30 university documents (handbooks, fee schedules, course catalogs)." | Laiba | COMPLETED BUT NOT VERIFIED | 32 docs, 32 chunks indexed | **docs are placeholders — must be replaced with real PDFs** |
| C1.2 | "Build a RAG pipeline using an open-source embedding model and a vector store." | Laiba | COMPLETED AND VERIFIED | all-MiniLM-L6-v2 + FAISS, `data/index/faiss.index` (49 KB) | — |
| C1.3 | "Implement a 4-agent LangGraph pipeline: Router, Retrieval, Tool, and Answer+Verifier agents." | Hajra | COMPLETED AND VERIFIED | `graph.py` compiles; 6 nodes, conditional edges; trace shows all firing | — |
| C1.4 | "Integrate a GPA/CGPA calculator and a date calculator as callable tools." | Ayesha | COMPLETED AND VERIFIED | `tools/gpa.py`, `tools/date.py`; 15/15 unit tests pass | — |
| C1.5 | "Evaluate on a test set of 30 questions, including at least 8 tool-requiring and 4 out-of-scope questions." | Horiya | COMPLETED AND VERIFIED | `eval/testset.jsonl`: 30 rows = 18 doc + 8 tool + 4 OOS | — |

### C2. System components

| # | Requirement (verbatim) | Owner | Status | Evidence | Remaining action |
|---|---|---|---|---|---|
| C2.1 | Router: "Decides whether a query needs documents, a tool, both, or is out of scope." | Ayesha | COMPLETED BUT NOT VERIFIED | `agents/router.py`, 4-way prompt, fails safe to docs | **logic never executed — needs API key** |
| C2.2 | Retrieval: "Rewrites the query into a search query; retrieves top 3–5 chunks." | Laiba | COMPLETED AND VERIFIED | `agents/retrieval.py`; rewrite + top-5 | rewrite uses LLM when key present, else passthrough |
| C2.3 | Tool: "Calls GPA calculator or date calculator based on query type." | Ayesha | COMPLETED BUT NOT VERIFIED | `agents/tool_agent.py` | **LLM tool selection never executed** |
| C2.4 | Answer+Verifier: "Generates an answer with citations; checks grounding; retries if unsupported (max 2 retries)." | Hajra | COMPLETED BUT NOT VERIFIED | `agents/answer.py`, `agents/verifier.py`, retry edge capped at 2 | **verifier LLM never executed; retry loop never triggered** |

### C3. Deliverables

| # | Requirement (verbatim) | Owner | Status | Evidence | Remaining action |
|---|---|---|---|---|---|
| C3.1 | "Working LangGraph pipeline with ≥30 indexed documents." | Hajra | COMPLETED AND VERIFIED | runs end to end on 32 docs | real docs still needed |
| C3.2 | "Test set of 30 questions with reference answers." | Horiya | COMPLETED AND VERIFIED | 30/30 have reference answers + 18 have gold chunk IDs | — |
| C3.3 | "Evaluation table: Retrieval recall@k, answer correctness (1–5 LLM judge), tool accuracy." | Horiya | IN PROGRESS | `eval/metrics.py` prints all four | correctness needs judge → **blocked on key** |
| C3.4 | "4–6 page report (IEEE format) with architecture diagram and 3 failure-case analyses." | Hajra | IN PROGRESS | Fig. 1 rendered; 3 cases scoped | write body, produce .docx |

### C4. Evaluation criteria

| # | Requirement (verbatim) | Status | Evidence |
|---|---|---|---|
| C4.1 | "Measure recall@k: is the correct source chunk retrieved?" | COMPLETED AND VERIFIED | recall@1 94%, recall@3 100%, recall@5 100% |
| C4.2 | "Answer faithfulness scored 1–5 by an LLM judge; manually verify 10 questions." | BLOCKED | judge written; needs key. Manual verification needs real docs |
| C4.3 | "Tool accuracy: correct output on tool-requiring questions." | BLOCKED | 2/8 offline — router never routes to tools without LLM |
| C4.4 | "Correct 'I don't know' rate on out-of-scope questions." | BLOCKED | 0/4 offline — router offline, see STATUS.md analysis |

## D. Engineering requirements not stated by the lecturer but needed to submit

| # | Item | Status | Notes |
|---|---|---|---|
| D1 | `groq` package installed | BLOCKED→IN PROGRESS | not installed; installing now — **without it the LLM path raises ImportError even with a key** |
| D2 | PDF → text extraction for real documents | PENDING | `build_index.py` only reads .txt/.md; real docs are PDFs |
| D3 | V1/V2 baselines runnable offline | PENDING | currently raise without a key |
| D4 | Requirements lock file | PENDING | `pip freeze > requirements.lock.txt` |
| D5 | Reproducibility check (clean install) | PENDING | Sunday |
| D6 | Presentation deck | PENDING | 30 marks |
| D7 | Submission ZIP | PENDING | — |

---

## E. Verification log

| Check | Command | Result | Date |
|---|---|---|---|
| Full suite | `python -m pytest tests/ -q` | **23 passed** | 4 Dec, after tool-route fix |
| Retrieval smoke | `python tests/test_retrieval.py` | gold document in top-3 for all 10 | 4 Dec, after audit |
| Pipeline end-to-end | `python graph.py "..."` | runs, 4 nodes fire | 3 Dec 21:50 |
| Evaluation | `python eval/run_eval.py --mode v3_full` | 30 rows written | 3 Dec 21:58 |
| Metrics | `python eval/metrics.py` | recall@1 94%, @3 100% | 3 Dec 22:00 |
| Architecture figure | `python report/figures/architecture.py` | PNG 164 KB, 300 dpi | 3 Dec 22:05 |

---

## F. Genuine blockers requiring the user

| # | Blocker | Why it matters | Unblocks |
|---|---|---|---|
| F1 | **Groq API key** | Router, tool selection, LLM answers, verifier, judge — the entire LLM half | C2.1, C2.3, C2.4, C3.3, C4.2, C4.3, C4.4 |
| F2 | **Roll numbers for all four members** | Explicitly required in the report (A3); not in the roster for Group 1 | A3 |
| F3 | **Real FAST-NU PDFs** | Placeholder corpus is synthetic; manual verification (C4.2) and honest failure analysis depend on real text | C1.1, C4.2 |

**None of these can be fabricated.** Everything not in section F will be completed and verified.

---

## G. Progress log

### Session 2 — Thu 3 Dec, 22:15 to 23:05

| Item | Was | Now | Evidence |
|---|---|---|---|
| D1 `groq` installed | missing | **COMPLETED AND VERIFIED** | importable in venv |
| D2 PDF extraction | missing | **COMPLETED BUT NOT VERIFIED** | `scripts/extract_pdfs.py` written; no real PDF to test against yet |
| D3 V1/V2 offline handling | raised raw error | **COMPLETED AND VERIFIED** | `run_eval.py` records `status=error`; `metrics.py` excludes and reports them |
| D4 requirements lock | missing | **COMPLETED AND VERIFIED** | `requirements.lock.txt`, 90 packages |
| C3.4 report | skeleton only | **COMPLETED BUT NOT VERIFIED** | `report/build_report.py` generates .docx from live data files |
| C3.3 eval table | partial | **IN PROGRESS** | table builds; correctness column needs judge |
| — figures | 1 of 3 | **COMPLETED AND VERIFIED** | `fig2_recall.png`, `fig3_routes.png` generated; `fig1` needs judge |
| D6 presentation | not started | **PENDING** | next |
| D7 ZIP | not started | **PENDING** | after report is final |

Full evaluation re-run after the harness change: 90 rows, V1/V2 correctly marked
`status=error`, V3 measured (recall@1 94%, recall@3 100%).

Report builder carries an automatic integrity check: it scans `data/raw/` for the
placeholder banner and injects a BUILD WARNING into the corpus section if any
remain. It currently fires on 32 of 32.

### Session 2, continued — 23:05 to 23:40

| Item | Status | Evidence |
|---|---|---|
| C3.4 report (.docx) | **COMPLETED BUT NOT VERIFIED** | 240 KB, 2 sections, ~1,900 words + 2 figures + 2 tables |
| D6 presentation | **COMPLETED AND VERIFIED** | Reworked as a **live code walkthrough**, not slides. `scripts/demo.py` runs all four routes from real graph state; `PRESENTATION.md` is the 20-minute runbook. PPTX deleted by request. |
| D7 submission ZIP | **COMPLETED AND VERIFIED** | 619 KB, 79 files; extracts clean, 10 required files present, no caches or secrets |
| Report figures | **COMPLETED AND VERIFIED** | `fig2_recall.png`, `fig3_routes.png`; `fig1` still needs judge |
| — | | |

### Still blocked

Everything in section F1 — the entire LLM half. `.env` does not exist as of
23:40. On the key appearing, this is the full remaining sequence:

```
python eval/run_eval.py --all
python eval/judge.py
python eval/charts.py
python eval/metrics.py
python report/build_report.py
python report/build_slides.py
python scripts/build_submission.py
```

Each script regenerates its output from the result files, so the report, slides
and ZIP all pick up the new numbers without any manual editing.

---

## H. Final status — Fri 4 Dec

**The corpus is real.** 41 documents extracted from official FAST-NUCES
publications (Academic Rules 2026, Student Handbook 2026, MS Handbook 2026, plus
the live fee-structure and schedule pages). See `data/raw/SOURCES.md`.

**The evaluation is complete.** 90 of 90 rows, zero errors.

| System | R@1 | R@3 | Correctness | Tool acc. | Refusal |
|---|---|---|---|---|---|
| V1 — LLM only | n/a | n/a | 2.67 | 8/8 | 0/4 |
| V2 — retrieval only | 56% | 100% | 2.83 | 6/8 | 0/4 |
| V3 — full agentic | 44% | 94% | **3.63** | **8/8** | **4/4** |

| # | Requirement | Status |
|---|---|---|
| C1.1 | ≥30 university documents | **COMPLETED AND VERIFIED** — 41, all official |
| C1.2 | RAG with embedding model + vector store | **COMPLETED AND VERIFIED** |
| C1.3 | 4-agent LangGraph pipeline | **COMPLETED AND VERIFIED** |
| C1.4 | Two callable tools | **COMPLETED AND VERIFIED** — 15/15 tests, 8/8 eval |
| C1.5 | 30-question test set (8 tool, 4 out-of-scope) | **COMPLETED AND VERIFIED** |
| C3.3 | Evaluation table: recall@k, correctness, tool accuracy | **COMPLETED AND VERIFIED** |
| C4.2a | LLM judge 1–5 | **COMPLETED AND VERIFIED** |
| C4.2b | Manual verification of 10 answers | **COMPLETED AND VERIFIED** — 10/10 supported by source; judge agreed exactly on 3/10; 7 references found defective. Record in `eval/manual_verification.csv`, reported in Section VI-A |
| C4.3 | Tool accuracy | **COMPLETED AND VERIFIED** — 8/8 |
| C4.4 | Out-of-scope refusal rate | **COMPLETED AND VERIFIED** — 4/4 |
| B2 | Evaluation against baseline | **COMPLETED AND VERIFIED** — three-way comparison |
| C3.4 | 4–6 page IEEE report | **COMPLETED AND VERIFIED** — 4 pages, 3,091 words, measured in Word |
| D6 | Presentation | **COMPLETED AND VERIFIED** — live demo + runbook |
| D7 | Submission ZIP | **COMPLETED AND VERIFIED** — extracts clean, no secrets |
| A3 | Names and roll numbers in the report | **COMPLETED AND VERIFIED** — byline and contributions: Hajra Abid 26L-8019, Laiba Azeem 26L-8034, Horiya 26L-8035, Ayesha Kanwal 26L-8016 |
| A9 | Roles assigned to each member | **COMPLETED AND VERIFIED** — `ROLES.md`, and Table IV in the report |
| C4.2b | Manual verification of 10 answers | **COMPLETED AND VERIFIED** — see below |

### Human validation result

Ten answers were checked by hand against the source PDFs. All ten are supported
by the document they cite, but the judge agreed with the human score on only
three of the ten (mean judge 2.50 against mean human 4.80).

The cause was in the test data, not the system: **seven of the ten automatically
extracted reference answers misstated the document** — six because sentence
similarity selected the adjacent sentence instead of the one answering the
question, and one (Q13) because both its reference and its gold identifier were
taken from the master's handbook while the question asks about the bachelor's
degree.

**Repaired.** The seven references were rewritten from the source text (not from
the system's answer), the Q13 gold identifier was corrected, and the affected
twenty-one rows (7 questions × 3 systems) were re-judged.

| | Before repair | After repair |
|---|---|---|
| Judge–human agreement | 3/10 | **6/10** |
| Mean judge score (ten items) | 2.50 | **4.20** |
| V1 correctness | 2.67 | 2.63 |
| V2 correctness | 2.83 | **3.33** |
| V3 correctness | 3.63 | **4.20** |

The repair raised the two retrieval-based systems and left the LLM-only baseline
flat — the pattern expected if the defect was in the reference, not the answers.
Reported in Section VI-A of the report. Artefacts: `eval/reference_patch.json`,
`eval/apply_reference_patch.py`, `eval/rejudge_references.py`,
`eval/judged_before_repair.csv`.

### Still outstanding

| # | Item | Owner |
|---|---|---|
| A4 | Contribution statements in each person's own words (drafted text is in place, each member should rewrite theirs) | each member |
| — | The other twenty reference answers remain unexamined | Horiya |
| D6 | Rehearse the live demo end to end | team |

---

## I. Submission hygiene — Fri 4 Dec

### Owner tags removed

`OWNER: <name>` headers were removed from **28 source files**. Ownership now lives
in `ROLES.md`, Table IV of the report and the Contribution Statements — three
places a reader can check, and none of them inside the code. An owner comment in
a shared codebase reads as a permission marking, and invites a marker to ask why
a file belongs to one person when the group submitted it together.

### Ownership moved so each member presents one block

`agents/answer.py` and `agents/verifier.py` moved from Hajra to **Horiya**, whose
role is now *generation, verification and evaluation*. That gives every member a
single contiguous slot in the presentation instead of Hajra speaking at both ends
of it. Updated in three places: `ROLES.md`, Table IV, and the Contribution
Statements.

### Contribution statements

Rewritten as **first-person statements**, one paragraph per member, each naming
the files and report sections that person owns. The brief requires a contribution
statement from every member; a first-person statement is also the thing you can
defend if asked "what exactly did you do?".

### Originality check

`scripts/originality_check.py` compares the report against the 41 indexed
university documents — the likeliest source of accidental similarity, since the
project is built on them.

| | |
|---|---|
| Blocks checked | 61 |
| Corpus windows indexed | 29,311 |
| Window length | 8 words |
| Overlapping runs found | **0** |

An eight-word window is long enough that a match means copying rather than
coincidence. The report reproduces no run of eight words from any source document.

**What this does not prove.** It is not Turnitin. It does not test against the open
internet, and it says nothing about Turnitin's AI-writing indicator, which is a
different check with a published false-positive rate. Run the real check on the
final .docx the day you submit.

### Demo readiness

Every command in `PRESENTATION.md` was run on 4 Dec and the real output pasted
into §7 of that file, with the lines each speaker should point at.

Two fixes came out of it, both about what the panel would have seen:

1. **`eval/metrics.py` printed neither correctness nor faithfulness.** It was
   described as the command that produces the numbers Horiya quotes, but the two
   judge columns had to be read from elsewhere. Both are printed now, and V1's
   recall reads `n/a (this baseline performs no retrieval)` instead of `0/18
   (0%)`, which looked like a broken retriever rather than a design choice.
2. **HuggingFace printed a progress bar and an unauthenticated-Hub warning**
   during model load — on a projector that reads as a failure. Suppressed in
   `retrieval/index.py`; the logger has to be silenced *after* the transformers
   import, because importing it resets logging.

---

## J. Independent audit — Fri 4 Dec

Six defects were reported and all six are fixed and verified.

| # | Defect | Fix | Verified by |
|---|---|---|---|
| 1 | Fig. 3 rendered empty axes; legend promised recall@5 that Table II did not show | `charts.py` compared document-level gold ids against chunk-level retrieved ids exactly, scoring every question a miss. Now matches on the document part. Legend reduced to recall@1 and recall@3, matching Table II; V1 dropped from the figure because it performs no retrieval | Figure re-rendered at 300 dpi: 56/100 and 44/94 |
| 2 | Required faithfulness (1–5) metric absent from Table II | Added `Faith.` column, read from `judged.csv`; Section V defines it; Section VI interprets the progression | V1 2.57, V2 2.93, V3 3.70 |
| 3 | Section V named one model, then claimed the judge was a different model | The claim now derives from the results file. A `generator_model` column is written per row by `run_eval.py`. The historical run did not record it, and a clean single-model re-run was measured at ~2 min/row (≈3 h, past the daily cap), so Section V states the model history and the attribution gap, and Section VIII carries the caveat | `eval/run_eval.py`, `build_report.model_text` |
| 4 | V3's lower R@1 blamed on routing redirecting questions | Replaced with a measurement: `recall_diagnosis()` counts both causes. Routing diverted **0** of 18; the query rewrite displaced the gold document at rank 1 on **2** of 18 | Printed from the data at build time |
| 5 | Code-to-report consistency unverified | Max-2 retry confirmed in `after_verify`; `.split(".")[-1]` normalisation confirmed in `call_tool`; `pytest` was **not installed** and `tests/test_retrieval.py` still named the deleted synthetic documents | `pytest tests/ -q` → 16 passed |
| 6 | Title ran together, Appendix A lost its line breaks, page limit unverified | `add_run` drops `\n`; added `add_lines()` writing real `<w:br/>`. Both verified present in the .docx XML | 5 pages, measured in Word |

**Report:** 5 pages, 3,658 words — inside the 4–6 page band.

**ZIP:** rebuilt; `.env` and `.venv` excluded and checked for in the archive.

### Found by live testing — tool route answered with a refusal

The demo query *"Calculate my GPA: A in 3 credits, B+ in 4 credits, C in 3 credits"*
routed to `tool`, the calculator returned 3.13 correctly, and the answer was the
refusal. Two defects compounded:

1. `agents/answer.py` — the answer prompt was written for documents only ("cite every
   claim as [Source, p.N]"). On a tool-only route there are no chunks, so the model
   treated the evidence as empty despite the `[Tool: ...]` block and emitted the
   refusal.
2. `agents/verifier.py` — the rubric said "hedged, or 'I don't have enough
   information' answers are grounded=true", so the verifier blessed the refusal and
   the retry loop never fired. The pipeline's own safety net certified its own
   failure.

Fixed in three places: the answer prompt now states that a tool result is evidence
and must be reported; `_finalize()` substitutes the computed value whenever the model
refuses a question a tool has answered; and the verifier now marks a refusal
ungrounded when a tool result is present.

Verified live: same query now answers **"Your GPA is 3.13."** with `route=tool`,
`grounded=True`. Seven regression tests in `tests/test_answer.py` pin the behaviour;
suite is 23 passing.

**A second defect, found by the same fix.** The first version of the verifier
change said a refusal is grounded only "when the evidence really contains no
answer", which invited the verifier to judge whether the documents *ought* to
answer. A question the corpus genuinely cannot answer ("how many days until the
final exam") was then retried twice and still refused. The prompt now accepts
refusals unconditionally except when a `[Tool result]` is present — the narrow
case the fix was for. Re-verified: that query now returns `retries=0`,
`grounded=True`, with the refusal intact.

**Why the evaluation missed it.** All eight tool questions in `eval/results.csv` took
the identical route — `tool`, zero chunks — and answered correctly. That includes q19,
which is the same GPA question and was answered "Your GPA is 3.13." at the time. The
failure is therefore **intermittent**: at temperature 0 the model still occasionally
ignores the `[Tool: ...]` block and follows the document-only refusal rule. This is
why a stronger prompt is not a fix on its own, and why `_finalize()` is a
deterministic guard: the refusal can never reach the user while a tool result exists,
whatever the model does.

`eval/results.csv` predates this fix. The guard fires only when a tool call succeeds
and the model refuses anyway, which is a path the eight evaluated tool rows did not
take, so those measurements remain valid. Re-running to confirm is not possible on
the current quota, and the report does not claim otherwise.
