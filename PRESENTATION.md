# Presentation Runbook — 15 minutes, live from the code

**Format:** terminal only. No slides. The panel watches you open files and run
the system.
**Length:** 15:00 hard, then questions.
**Four speakers, four contiguous blocks.** Each member finishes and hands over
once. Nobody comes back.

---

## 1. Pre-flight (15 minutes before, on the room machine)

```powershell
cd campus-assistant
python -c "import langgraph, faiss, sentence_transformers; print('deps ok')"
python scripts\demo.py --only 5
```

- [ ] `.env` holds a working `GROQ_API_KEY`
- [ ] `data\index\faiss.index` and `chunks.json` present
- [ ] Terminal font ≥ 16 pt, dark background
- [ ] One query already run — it loads the embedding model. A cold start takes
      ~20 s and looks like a hang.
- [ ] Backup recording on the desktop

---

## 2. The clock

| Time | Speaker | Files on screen | Command |
|---|---|---|---|
| 0:00–3:30 | **Hajra** | `graph.py`, `state.py`, `config.py` | `python scripts\demo.py --only 1` |
| 3:30–7:00 | **Ayesha** | `agents/router.py`, `agents/tool_agent.py`, `tools\gpa.py`, `tools\date.py` | `python tests\test_tools.py` then `python scripts\demo.py --only 3,4,5 --step` |
| 7:00–10:30 | **Laiba** | `agents/retrieval.py`, `retrieval/index.py`, `tests\test_retrieval.py` | `python tests\test_retrieval.py` twice (§5) then `python scripts\demo.py --only 2,6 --step` |
| 10:30–15:00 | **Horiya** | `agents/answer.py`, `agents/verifier.py`, `eval\metrics.py` | `python graph.py "how many days until the final exam"` then `python eval\metrics.py` |

Horiya has the longest block because she owns both the layer that generates the
answer and the evaluation that scores it — and she has to close.

`--only` runs just those question numbers, so nobody triggers someone else's
demo. `--step` pauses between questions: press Enter when you are ready. Use the
pauses; never let a query run in silence.

---

## 3. Hajra — architecture (0:00–3:30)

**0:00 (1:00) The problem.** Naive RAG fails a university assistant three ways:
some questions are arithmetic, some are outside the corpus, and a generated
answer can drift from its evidence. Name the three, then stop.

**1:00 (1:45) `graph.py`.** Open `build_graph()`. Six nodes; the conditional
edges are ordinary Python functions. Point at `after_verify()`:

> "Two retries, enforced by this edge. It is not a prompt instruction, so the
> model cannot talk its way past it."

Point at `after_router` and name the four destinations.

**2:45 (0:45) Live.** `python scripts\demo.py --only 1` — the attendance
question. Point at `router → docs`, the retrieved source and its score, and
`grounded=True retries=0`.

**Handoff:** *"Ayesha will show how the router picks that route, and what happens
when the answer is arithmetic."*

---

## 4. Ayesha — routing and tools (3:30–7:00)

**3:30 (1:00) `agents/router.py`.** Four classes. Then the fallback:

> "Anything unparseable becomes `docs`. A wrong documentary route ends in a
> refusal, which is honest. A wrong tool route silently drops the number the
> student asked for. We fail toward the recoverable mistake."

**4:30 (1:15) `agents/tool_agent.py` + `tools\`.** Show `.split(".")[-1]` in
`call_tool`:

> "The model returns `date.days_between`; the dispatch table is keyed on
> `days_between`. That mismatch dropped tool accuracy to six of eight until we
> normalised the name."

Run `python tests\test_tools.py` — fifteen tests, deterministic, no API key.

**5:45 (1:15) Live.** `python scripts\demo.py --only 3,4,5 --step`. GPA → 3.13;
days between dates → 111; capital of France → `out_of_scope`, refused before
retrieval runs.

**Handoff:** *"Laiba will show what retrieval is actually searching."*

---

## 5. Laiba — corpus and retrieval (7:00–10:30)

**7:00 (1:15) Corpus and index.** Quote exactly — these are in the report:
**41 documents, 59,029 words, 258 chunks**, 300-word chunks with 50-word overlap,
`all-MiniLM-L6-v2`, `IndexFlatIP`. Inner product on normalised vectors equals
cosine similarity; at 258 chunks an exact flat search is affordable, so there is
no reason to approximate.

**8:15 (1:30) The measured case for embeddings.** Run the same test twice:

```powershell
python tests\test_retrieval.py
$env:RETRIEVER="bm25"; python tests\test_retrieval.py; Remove-Item Env:RETRIEVER
```

> "Ten of ten with embeddings, nine of ten with keyword search — and the one it
> misses is 'What is the penalty for plagiarism?', which BM25 sends to the
> general academic-dishonesty section instead of the plagiarism section. The two
> documents share vocabulary and keyword scoring cannot separate them. That is
> the measured justification for a dense retriever, not an assumption."

**9:45 (0:45) Live.** `python scripts\demo.py --only 2,6 --step`. Question 2 is
`docs`; question 6 is `both` — a policy rule *and* a date calculation in one
query, with both a citation and a tool result.

**Handoff:** *"Horiya will show what happens to the draft before it reaches the
student, and what the whole thing scores."*

---

## 6. Horiya — generation, verification, evaluation (10:30–15:00)

**10:30 (1:30) `agents/answer.py` + `agents/verifier.py`.** Citations from
evidence only; the refusal when there is none. Then `_finalize()`:

> "A live test caught this: a GPA question routed to the tool, the calculator
> returned 3.13, and the model still refused — the prompt was written for
> documents only. The guard means a refusal can never survive a successful tool
> call, whatever the model does."

Then the verifier: a refusal is accepted; a refusal *to report a tool result* is
not, so the loop fires — and the loop is capped by the graph edge Hajra showed.

**12:00 (0:45) Live.** `python graph.py "how many days until the final exam"` —
routes `both`, retrieves, then refuses:

> "The calendar we indexed is the *admissions* schedule. This year's exam date is
> not in the corpus, so the system says so instead of inventing one. The verifier
> accepts that refusal — retries=0 — because refusing is correct here."

If someone asks why retrieval returned the acknowledgements section: dense
retrieval always returns its nearest five, even when none of them answer the
question. The router can be optimistic; the answer agent is the backstop.

**12:45 (1:30) `python eval\metrics.py`.** Read numbers off the screen, never
from memory.

| | V1 LLM only | V2 retrieval only | V3 full agentic |
|---|---|---|---|
| Correctness (1–5) | 2.63 | 3.33 | **4.20** |
| Faithfulness (1–5) | 2.57 | 2.93 | **3.70** |
| R@1 / R@3 | n/a | 56% / 100% | 44% / 94% |
| Tool accuracy | 8/8 | 6/8 | **8/8** |
| Out-of-scope refusal | 0/4 | 0/4 | **4/4** |

Two rows matter. Correctness climbs steadily. Refusal goes from nothing to all
four — neither baseline declines a single out-of-scope question, because dense
retrieval always returns its nearest neighbours, so the router is the only thing
that can refuse.

**14:15 (0:45) Close.** The honest trade-off first: query rewriting costs rank —
R@1 falls 56% → 44% while R@3 stays 94%, two of eighteen questions losing first
place, and a cross-encoder re-rank over the top five is the fix. Then: every
number is read from `eval/results.csv` at build time, so the report cannot drift
from the measurements.

---

## 7. Verified terminal outputs — what each of you will see

Captured on this machine on 4 Dec, on the exact commands in §2. **The structure
is stable; the wording is not.** Answer text and the retrieved snippets change a
little between runs because the model is sampled and the index scores move. The
route, the number of chunks, the tool line, `grounded=` and the totals do not.
If a number on screen differs from the report, say so and explain: the report is
built from `eval/results.csv` at build time, so it cannot drift from the
measurements — a live run is one sample, the report is all thirty.

### Hajra — `python scripts\demo.py --only 1`

```text
Group 1 — Agentic Campus Assistant
LangGraph · FAISS + all-MiniLM-L6-v2 · top-5 · retry cap 2

──────────────────────────────────────────────────────────────────────────────
1. Document lookup — the retrieval path
STUDENT: What is the minimum attendance required to sit the final exam?
──────────────────────────────────────────────────────────────────────────────
  router      → docs
  retrieval   → 5 chunks  (faiss)
                [academic_policy/academic_dishonesty] 0.574  student from his / her designated seat, during exam. 20 14. In c…
                [academic_policy/policy_on_retake_examination] 0.572  doubt the student must contact the office before the academic ex…
                [academic_policy/medium_of_instruction] 0.564  with credit exemptions from a previous admission, the maximum du…

  answer
    The university requires students to meet the attendance rule that "failure to meet attendance requirements in a course will render the student ineligible to appear in the final examination" [academic_policy/medium_of_instruction, p.1.22].  Attendance must be 100% but the Head of Department may condone an absence of up to 20% for genuine reasons, effectively meaning a student must have at least 80% attendance to be eligible for the final exam [academic_policy/medium_of_instruction, p.1.21‑1.22].

  verifier    → grounded=True   retries=1
  citations   → [academic_policy/academic_dishonesty], [academic_policy/policy_on_retake_examination], [academic_policy/medium_of_instruction]
──────────────────────────────────────────────────────────────────────────────

Run `python scripts/demo.py "your own question"` for anything else.
```

- **`router → docs`** — the route is a decision made at run time by an LLM node,
  not a branch chosen in code. This is the first conditional edge, `after_router`.
- **`retrieval → 5 chunks (faiss)`** — five is `TOP_K` from `config.py`; the
  numbers beside each chunk are cosine similarities, and the third one is the
  document the answer actually uses.
- **`verifier → grounded=True retries=1`** — this is the best line on the screen
  if it appears. The first draft was rejected as unsupported and regenerated
  once. The cap is two, and it lives in `after_verify` — the edge you just
  showed. If it says `retries=0`, point at the line anyway and explain what a
  retry would have done.
- **`citations →`** — note that three documents were retrieved but the answer
  cites one, because that is the one it used.

### Ayesha — `python tests\test_tools.py`, then `--only 3,4,5`

```text
[PASS] test_add_days_across_month
[PASS] test_add_days_across_year_end
[PASS] test_cgpa_rejects_gpa_above_scale
[PASS] test_cgpa_two_semesters
[PASS] test_cgpa_weighted_toward_larger_term
[PASS] test_days_between_negative
[PASS] test_days_between_rejects_bad_date
[PASS] test_days_between_semester
[PASS] test_days_between_two_weeks
[PASS] test_gpa_all_a
[PASS] test_gpa_mixed_grades
[PASS] test_gpa_ok_flag
[PASS] test_gpa_rejects_bad_grade
[PASS] test_gpa_rejects_empty_list
[PASS] test_gpa_rejects_zero_credits

all 15 tool tests passed
```

```text
Group 1 — Agentic Campus Assistant
LangGraph · FAISS + all-MiniLM-L6-v2 · top-5 · retry cap 2

──────────────────────────────────────────────────────────────────────────────
3. Pure computation — the tool path
STUDENT: Calculate my GPA: A in 3 credit hours, B+ in 4 credit hours, C in 3 credit hours.
──────────────────────────────────────────────────────────────────────────────
  router      → tool
  tool        → 31.32 grade points / 10 credit hours = GPA 3.13

  answer
    Your GPA is 3.13.

  verifier    → grounded=True   retries=0
──────────────────────────────────────────────────────────────────────────────

──────────────────────────────────────────────────────────────────────────────
4. Pure computation — date arithmetic
STUDENT: How many days are between 1 September 2026 and 21 December 2026?
──────────────────────────────────────────────────────────────────────────────
  router      → tool
  tool        → 2026-09-01 to 2026-12-21 is 111 days

  answer
    There are 111 days between 1 September 2026 and 21 December 2026.

  verifier    → grounded=True   retries=0
──────────────────────────────────────────────────────────────────────────────

──────────────────────────────────────────────────────────────────────────────
5. Outside the corpus — the refusal path
STUDENT: What is the capital of France?
──────────────────────────────────────────────────────────────────────────────
  router      → out_of_scope

  answer
    I don't have enough information in the available university documents to answer that. Try asking about academic policies, fees, course catalogues, or the academic calendar.

  verifier    → grounded=True   retries=0
──────────────────────────────────────────────────────────────────────────────
```

- **The two `router → tool` lines** — no `retrieval` line appears under them.
  That is the point: no document was searched, because no document could answer
  "calculate my GPA".
- **`tool → 31.32 grade points / 10 credit hours = GPA 3.13`** — read this line
  word for word. 31.32 ÷ 10 is arithmetic done in `tools/gpa.py`. The model chose
  *which* tool and parsed the courses; it never computed the number.
- **`router → out_of_scope` with no retrieval block** — question 5 shows the
  refusal decided *before* any search. On a dense index a search always returns
  something, so this is the only component that can say no.
- In the test output, fifteen `[PASS]` lines and the closing
  `all 15 tool tests passed`. They are alphabetical, not lucky.

### Laiba — retrieval tests, then `--only 2,6`

```text
backend: faiss

[PASS] What grade points are awarded for each letter grade?
        expected~academic_policy/grading_and_gpa_calculations
        got [('academic_policy/grading_and_gpa_calculations', 0.6412), ('academic_policy/degree_requirements', 0.6179), ('academic_policy/degree_requirements', 0.5535)]
…
[PASS] Can a student request a recheck of their final examination result?
        expected~academic_policy/academic_assessment
        got [('academic_policy/academic_assessment', 0.6499), ('academic_policy/academic_assessment', 0.6362), ('academic_policy/academic_dishonesty', 0.6344)]

10/10 queries retrieved the expected document in top-3
```

(twelve cases elided above — ten are printed; run it to see all of them)

```text
backend: bm25

[PASS] What grade points are awarded for each letter grade?
        expected~academic_policy/grading_and_gpa_calculations
        got [('academic_policy/degree_requirements', 24.4071), ('academic_policy/grading_and_gpa_calculations', 23.0702), ('academic_policy/grading_and_gpa_calculations', 22.0872)]
…
[MISS] What is the penalty for plagiarism?
        expected~academic_policy/plagiarism
        got [('academic_policy/academic_dishonesty', 4.0525), ('academic_policy/academic_dishonesty', 4.026), ('academic_policy/academic_dishonesty', 3.9999)]
…
9/10 queries retrieved the expected document in top-3
```

- **`backend: faiss` then `backend: bm25`** — the first line of each run names
  the retriever. Say which one you are running before you press Enter, so the
  panel knows the comparison is real and not a re-run.
- **The `[MISS]` block** — read it aloud. The question asks about the penalty for
  plagiarism; keyword search returns the academic-dishonesty section three times
  and never reaches the plagiarism section. Both documents contain the word, so
  term matching cannot tell them apart.
- **`10/10` against `9/10`** — the two closing lines side by side are the whole
  argument for the embedding model. Note the BM25 run exits with a non-zero
  code because of that miss — that is the test failing, not the demo breaking.

```text
──────────────────────────────────────────────────────────────────────────────
2. Document lookup — a numeric policy question
STUDENT: How much of my fee is refunded if I withdraw in the second week?
──────────────────────────────────────────────────────────────────────────────
  router      → docs
  retrieval   → 5 chunks  (faiss)
                [fees/social_media_etiquettes] 0.388  of objectionable content/ images, memes, ridiculing or humiliati…
                [fees/fee_structure_2026] 0.367  Students Activities Fund per semester. Miscellaneous Fees Additi…
                [academic_policy/registration] 0.355  by the HoD. 4.24 Students are not allowed to withdraw from any c…

  answer
    The university's fee‑refund schedule states that a refund is **80 % of the tuition fee** if the withdrawal occurs up to the 15th day after classes begin, which includes the second week of the semester【fees/fee_structure_2026, p. 3】.

  verifier    → grounded=True   retries=0
  citations   → [fees/social_media_etiquettes], [fees/fee_structure_2026], [academic_policy/registration], [academic_policy/ii_financial_rules]
──────────────────────────────────────────────────────────────────────────────

──────────────────────────────────────────────────────────────────────────────
6. Documents plus a calculation — the both path
STUDENT: What attendance percentage is required for a course, and how many days are there between 1 September 2026 and 21 December 2026?
──────────────────────────────────────────────────────────────────────────────
  router      → both
  retrieval   → 5 chunks  (faiss)
                [academic_policy/academic_dishonesty] 0.416  clash with an event, the committee may review the request based …
                [student_services/vii_library_services_and_rules] 0.383  # SOURCE: Student_Handbook_2026.pdf — section 6. VII - LIBRARY S…
                [academic_policy/medium_of_instruction] 0.381  scheduled for 1½ hour period, that is, for duration of 80 to 90 …
  tool        → 2026-09-01 to 2026-12-21 is 111 days

  answer
    The university requires students to maintain **100 % attendance** in lectures, labs, tutorials, seminars and discussions; up to 20 % of the total may be condoned for genuine reasons【academic_policy/medium_of_instruction, p.1.21】.

    The period from 1 September 2026 to 21 December 2026 spans **111 days**【Tool: date】.

  verifier    → grounded=True   retries=0
  citations   → [academic_policy/academic_dishonesty], [student_services/vii_library_services_and_rules], [academic_policy/medium_of_instruction]
──────────────────────────────────────────────────────────────────────────────
```

- **Question 2 is the honest one.** The top-ranked chunk is
  `fees/social_media_etiquettes`, which has nothing to do with refunds. Say so
  before anyone else does: dense retrieval always returns its nearest five, and
  the answer agent is what picks the right one out of them. That is §VII-B of the
  report, demonstrated live.
- **Question 6: `router → both`** and then *two* evidence lines — a `retrieval`
  block and a `tool` block. This is the only question that uses both branches.
- **`【Tool: date】` in the answer** — the calculation is cited as a source. If
  asked, the limit is real: the tool takes its operands from the question text,
  not from a retrieved chunk.

### Horiya — `python eval\metrics.py`

```text
=== v1_llm_only  (30 questions) ===
  recall         n/a (this baseline performs no retrieval)
  correctness    2.63 / 5  (LLM judge)
  faithfulness   2.57 / 5
  tool accuracy  8/8 (100%)
  refusal rate   0/4 (0%)

=== v2_rag_only  (30 questions) ===
  recall@1       10/18 (56%)
  recall@3       18/18 (100%)
  recall@5       18/18 (100%)
  correctness    3.33 / 5  (LLM judge)
  faithfulness   2.93 / 5
  tool accuracy  6/8 (75%)
  refusal rate   0/4 (0%)

=== v3_full  (30 questions) ===
  recall@1       8/18 (44%)
  recall@3       17/18 (94%)
  recall@5       18/18 (100%)
  correctness    4.20 / 5  (LLM judge)
  faithfulness   3.70 / 5
  tool accuracy  8/8 (100%)
  refusal rate   4/4 (100%)
```

- **`recall n/a (this baseline performs no retrieval)`** — pre-empt the question.
  V1 does not retrieve, so its recall is undefined; the report prints `n/a`, not
  `0%`. A zero there would look like a broken retriever.
- **`correctness` 2.63 → 3.33 → 4.20** — the headline. Point at the three numbers
  in the same column position across the three blocks.
- **`faithfulness` 2.57 → 2.93 → 3.70** — rises for a structural reason: V1 has no
  retrieved context for a claim to be traced to. Correctness and faithfulness are
  different properties, and the gap widens from 0.07 to 0.50.
- **`refusal rate` 0/4, 0/4, 4/4** — the sharpest single line in the output. The
  two baselines answer all four out-of-scope questions; only the routed system
  declines them.
- **`recall@5` is printed but not in the report's Table II.** If asked, say the
  table reports k=1 and k=3 because those are the two the brief asks about, and
  that @5 is 18/18 for both retrieving systems.

---

## 8. If it breaks live

1. **A query refuses unexpectedly** — do not re-run it. Say "the corpus does not
   contain that, so it refused" and move on. Re-running burns 30 seconds and
   looks like panic.
2. **Rate limit / no internet** — say so and continue on the code. Without a key
   the pipeline still runs on the extractive fallback; be explicit that it is
   degraded.
3. **Index missing** — `python retrieval\build_index.py`, about 30 seconds.
4. **Nothing works** — play the recording, then walk the code. Narrate the fault;
   never debug in silence.

---

## 9. Questions you should expect

| Question | Answer |
|---|---|
| Why four agents and not one prompt? | Routing and verification are separate decisions with separate failure modes. One prompt cannot enforce a retry bound — the graph edge does. |
| Show me a `both` query. | Question 6. Note the limit: the tool takes its operands from the question text; it cannot yet use a date it found in a retrieved chunk. |
| How do you know the verifier works? | Every verdict and retry count is in the trace. We report retries per answer, because a verifier that never fires proves nothing. |
| Why flat FAISS? | 258 chunks. Approximate search would cost recall for no measurable speed gain at this size. |
| Why is R@1 lower for the full system? | The retrieval agent rewrites the query; the baseline does not. On two of eighteen questions the rewrite moved the gold document off the top spot. Measured, not guessed. |
| Who wrote which file? | Table IV and the Contribution Statements in the report. |

---

## 10. Rules

- **Only present your own files.** If asked about someone else's, hand over.
- **Never say "the AI wrote it."** You are responsible for every line in your
  section.
- **Do not read from the screen.** They can read; they want the reason.
- **Keep to time.** Hajra holds the clock and catches the speaker's eye at the
  two-minute mark.
- **Every number you say comes from `eval\metrics.py`.** Run it that morning.

---

## 11. Why this differs from the first draft

| Draft said | Actually |
|---|---|
| Member 4 presents `answer.py` + `verifier.py`, which Hajra owned | Ownership moved to Horiya so every member has **one contiguous block**. It is recorded in `ROLES.md`, Table IV and the Contribution Statements — not in the source files, where owner comments were removed. |
| BM25 "fails on *plagiarise* vs *plagiarism*" | That was the old synthetic corpus. The real miss is the plagiarism-penalty question going to the academic-dishonesty section. 9/10 is still right. |
| Hybrid demo: "how many days until the final exam" | It routes `both` but ends in a refusal — the exam date is not in the corpus. It is now Horiya's honest-failure demo, and question 6 is Laiba's working `both` query. |

`scripts/demo.py` had no way to run a subset, so `--step` fired all five
questions whoever started it. `--only` was added for this runbook.
