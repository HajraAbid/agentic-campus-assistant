# Agentic Campus Assistant: A Multi-Agent RAG Pipeline for University Query Answering

**Group 1** — MSDS Natural Language Processing, Fall 2026

Laiba Azeem, Ayesha Kanwal, Horiya, Hajra Abid

> **Drafting note.** This file is the skeleton and the source of truth for
> content. Final submission must be a Word or LaTeX document in IEEE
> two-column format, 4–6 pages. Section headings and the word budget below are
> sized so the assembled document lands at ~5 pages including figures.
>
> `[FILL]` marks content that does not exist yet. `[[measured]]` marks numbers
> already produced by the code — do not re-type them by hand, re-run the script
> and paste.

---

## Abstract

<!-- 150 words · Hajra -->
We present a multi-agent retrieval-augmented question-answering system for
university academic queries. The system indexes `[[N_docs]]` institutional
documents and answers questions about academic policy, fee structure, course
catalogues and the academic calendar. It is implemented as a four-agent
LangGraph pipeline — Router, Retrieval, Tool, and Answer+Verifier — in which a
routing agent selects between document retrieval, deterministic calculation
tools, or both, and a verifier checks each generated answer against retrieved
evidence, re-generating up to twice when grounding fails. Two deterministic
tools, a GPA/CGPA calculator and a date calculator, handle arithmetic that
retrieval cannot. On a 30-question test set containing tool-requiring and
out-of-scope questions, the full system is compared against an LLM-only baseline
and a retrieval-only baseline. We report retrieval recall, LLM-judged answer
correctness, tool accuracy and refusal behaviour, and analyse three
representative failure modes.

**Index Terms** — retrieval-augmented generation, multi-agent systems, LangGraph,
question answering, grounding verification, large language models.

---

## I. Introduction

<!-- 450 words · Hajra -->
*Purpose:* the problem (students need reliable answers to policy questions), why
plain RAG is insufficient, what this paper contributes.

Required points:
- University policy is scattered across handbooks, fee schedules, catalogues and
  calendars, and students receive inconsistent answers.
- A plain LLM hallucinates fee amounts and deadlines, which is worse than not
  answering.
- Three specific gaps a single-agent RAG system leaves open: [(i) some questions
  need computation, not retrieval; (ii) some questions are outside the corpus and
  must be refused; (iii) generated answers need checking against the retrieved
  evidence.]
- Contribution list: [4-agent LangGraph pipeline; two deterministic tools;
  grounding verifier with bounded retry; a 30-question evaluation covering
  tool-requiring and out-of-scope cases; a three-way baseline comparison.]

`[FILL]`

---

## II. Related Work

<!-- 400 words · Horiya -->
Required citations (use these, from the assignment specification):
- Lewis et al. (2020), Retrieval-Augmented Generation for Knowledge-Intensive NLP
  Tasks, NeurIPS.
- Yao et al. (2023), ReAct: Synergizing Reasoning and Acting in Language Models,
  ICLR.

Add two or three on agent orchestration or self-verification, e.g.:
- Asai et al. (2024), Self-RAG: Learning to Retrieve, Generate, and Critique
  through Self-Reflection, ICLR.
- One survey of multi-agent LLM systems.

`[FILL]` — position this work against ReAct (single agent, interleaved
reasoning/acting) and against plain RAG (retrieve once, generate once). The
distinction: explicit routing and an explicit post-hoc grounding check.

---

## III. System Design

<!-- 900 words · Hajra (architecture) + Ayesha (router, tools) · the longest section -->

### A. Pipeline overview

![Fig. 1: System architecture](figures/architecture.png)

*Fig. 1. The LangGraph `StateGraph`. The Router dispatches to retrieval, a
tool, or a refusal; retrieval and tool paths converge on the Answer Agent; the
Verifier either terminates or returns the answer for regeneration, bounded at
two retries.*

Describe: a single compiled `StateGraph` over a shared `CampusState` typed
dictionary; nodes are ordinary Python functions; conditional edges implement the
branching and the retry loop.

### B. Router Agent
<!-- Ayesha -->
Four-way classification: `docs`, `tool`, `both`, `out_of_scope`. Describe the
prompt, the few-shot examples, and the explicit instruction to prefer
`out_of_scope` when uncertain. Note the failure mode: over-routing to `tool`.

`[FILL]`

### C. Retrieval Agent
<!-- Laiba -->
Query rewriting, then top-k retrieval. Report the chunking parameters actually
used: `[[chunk_tokens]]` words with `[[chunk_overlap]]` overlap, `[[embed_model]]`
embeddings, `[[top_k]]` chunks returned, `[[index_type]]` backend.

`[FILL]`

### D. Tool Agent
<!-- Ayesha -->
Two deterministic tools. GPA: credit-weighted average over letter grades with a
4.0 scale; CGPA: credit-weighted average across semesters. Date: signed day
difference and day arithmetic. Argue why these must not be LLM-generated.
State the unit-test result: `[[tool_unit_tests]]`.

### E. Answer and Verifier Agents
<!-- Hajra -->
Answer agent composes from retrieved chunks and tool output only, with inline
citations. Verifier checks each claim against the evidence and returns a boolean
plus a reason; on failure the answer agent regenerates with the critique, up to
two times. Explain the hard cap and why it is enforced in the graph edge rather
than in the prompt.

---

## IV. Corpus and Indexing

<!-- 500 words · Laiba -->

**Table I. Corpus composition**

| Document category | Documents | Example sources |
|---|---|---|
| Academic policy | `[[n]]` | attendance, grading, examination, probation |
| Fees and finance | `[[n]]` | fee schedule, refunds, scholarships |
| Course catalogue | `[[n]]` | programme curricula, prerequisites |
| Academic calendar | `[[n]]` | semester dates, registration, examinations |
| Student services | `[[n]]` | library, hostel, LMS |
| **Total** | **`[[N_docs]]`** | |

`[FILL]` — describe collection (public university PDFs), extraction, cleaning,
splitting into section-level documents, and chunking. Report total chunks,
mean chunk length, and the vocabulary or token statistics.

---

## V. Evaluation Setup

<!-- 450 words · Horiya -->

- **Test set.** 30 questions: 18 answerable from documents, 8 requiring a tool,
  4 out of scope. Each has a reference answer; document questions also have gold
  chunk identifiers.
- **Metrics.** recall@k (k = 1, 3, 5); answer correctness 1–5 by LLM judge;
  tool accuracy (exact value match); refusal rate on out-of-scope questions.
- **Judge.** `[[judge_model]]`, temperature 0, fixed rubric reproduced in
  Appendix A.
- **Baselines.** V1 LLM-only; V2 retrieval-only; V3 full agentic system.
- **Manual verification.** 10 answers checked by hand against the source
  documents, with disagreements between judge and human reported.

`[FILL]` — reproduce the judge rubric verbatim.

---

## VI. Results

<!-- 500 words · Horiya -->

**Table II. Results on the 30-question test set**

| System | recall@1 | recall@3 | Correctness (1–5) | Tool accuracy | Refusal rate |
|---|---|---|---|---|---|
| V1 — LLM only | — | — | `[FILL]` | — | `[FILL]` |
| V2 — retrieval only | — | — | `[FILL]` | — | `[FILL]` |
| V3 — full agentic | `[[recall1]]` | `[[recall3]]` | `[FILL]` | `[FILL]` | `[FILL]` |

**Fig. 2.** Mean correctness across V1/V2/V3 (`eval/figs/fig1_v1_v2_v3.png`).

`[FILL]` — interpret. Where does V3 gain most? Where does it cost tokens or
latency for no gain? That negative result is more convincing than a clean sweep.

---

## VII. Failure Analysis

<!-- 550 words · Hajra (with whoever owns each case) -->

Three cases, each with: the question, what the system did, the agent responsible,
and the fix or the reason it is not fixable.

**Case 1 — Morphological gap in retrieval.** *Status: observed.*
A query using *plagiarise* does not retrieve a document that uses *plagiarism*.
Keyword retrieval (BM25) cannot bridge the inflection; dense embeddings can.
`[[confirm whether the embedding backend fixes this — compare BM25 vs FAISS]]`

**Case 2 — Router misclassification.** `[FILL]`
Suggested: a question that needs both a lookup and arithmetic being routed to
`docs` only, so the answer omits the computed number.

**Case 3 — Verifier accepts an ungrounded claim.** `[FILL]`
Suggested: the answer states a fee figure that appears nowhere in the retrieved
chunks but is topically adjacent, and the verifier passes it. Audit the verifier
prompt and report the rate at which this happens.

---

## VIII. Conclusion and Future Work

<!-- 200 words · Hajra -->
Summarise the measured result, not the ambition. Then two concrete extensions:
a re-ranking stage over retrieved chunks, and replacing the LLM judge with human
annotation on the full 30 questions.

`[FILL]`

---

## References

[1] P. Lewis et al., "Retrieval-Augmented Generation for Knowledge-Intensive NLP
Tasks," in *Advances in Neural Information Processing Systems (NeurIPS)*, 2020.

[2] S. Yao et al., "ReAct: Synergizing Reasoning and Acting in Language Models,"
in *Proc. ICLR*, 2023.

[3] A. Asai et al., "Self-RAG: Learning to Retrieve, Generate, and Critique
through Self-Reflection," in *Proc. ICLR*, 2024.

[4] `[FILL]` — at least one more, on multi-agent LLM orchestration.

---

## Appendix A — Judge Rubric

<!-- Horiya: paste the exact JUDGE_SYSTEM prompt from eval/judge.py -->

```
[FILL — copy the prompt verbatim from eval/judge.py]
```

---

## Contributions

<!-- Each person writes their own. Required by the specification. -->

**Laiba Azeem** — `[FILL: document collection, extraction and cleaning;
chunking and embedding; index construction; retrieval agent and query
rewriting; recall@k harness; Section IV.]`

**Ayesha Kanwal** — `[FILL: router agent and prompt design; GPA/CGPA and date
calculators; tool agent; unit tests; Sections III-B and III-D.]`

**Horiya** — `[FILL: 30-question test set construction with reference answers
and gold chunk identifiers; LLM judge harness; baseline runner; evaluation and
figures; Sections V, VI.]`

**Hajra Abid (Lead)** — `[FILL: project coordination and integration; LangGraph
state graph; answer and verifier agents; architecture figure; report assembly;
Sections I, III-A, III-E, VII, VIII.]`

---

## Formatting checklist before submission

- [ ] IEEE two-column, Times New Roman 10 pt, 8.5 × 11 in, 0.75 in margins
- [ ] Numbered sections in Roman numerals; figures and tables numbered and
      captioned above (tables) / below (figures)
- [ ] 4–6 pages **including** references — count it, don't estimate
- [ ] All four names and roll numbers on the title block
- [ ] Four contribution statements, each in that person's own words
- [ ] References in IEEE numeric style, cited in order of appearance
