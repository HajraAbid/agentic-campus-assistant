# Agentic Campus Assistant

A multi-agent retrieval-augmented question-answering system for university policy
questions. A routing agent decides whether a question needs the documents, a
calculation, both, or an answer it should decline; a retrieval agent searches a
FAISS index of 41 university documents; a tool agent performs GPA and date
arithmetic in plain Python; and an answer agent whose output is checked by a
verifier that can send it back for regeneration, twice.

Built with **LangGraph**, **FAISS**, **sentence-transformers** and the **Groq**
API. Everything runs on free and open-source components.

**Course:** MSDS Natural Language Processing, Fall 2026 — Group 1
**Team:** Hajra Abid (26L-8019) · Laiba Azeem (26L-8034) · Horiya (26L-8035) ·
Ayesha Kanwal (26L-8016)

---

## Results

Thirty questions — eighteen documentary, eight requiring calculation, four
outside the corpus — run through three systems on identical inputs.

| System | R@1 | R@3 | Correctness | Faithfulness | Tool acc. | Refusal |
|---|---|---|---|---|---|---|
| V1 — LLM only | n/a | n/a | 2.63 | 2.57 | 8/8 | 0/4 |
| V2 — retrieval only | 56% | 100% | 3.33 | 2.93 | 6/8 | 0/4 |
| **V3 — full agentic** | 44% | **94%** | **4.20** | **3.70** | **8/8** | **4/4** |

Correctness and faithfulness are mean scores from an LLM judge on a 1–5 scale.
V1 performs no retrieval, so its recall is undefined rather than zero.

The full analysis — including three failure cases, a manual verification of ten
answers against the source PDFs, and the correction of seven defective reference
answers — is in `report/Group1_Agentic_Campus_Assistant_Report.docx`.

---

## Quickstart

```powershell
python -m venv .venv
.venv\Scripts\activate
pip install -r requirements.txt

copy .env.example .env          # then paste a free Groq key from console.groq.com/keys
```

The FAISS index and the extracted corpus are committed, so nothing needs
building before the first run:

```powershell
python scripts\demo.py --only 1
python eval\metrics.py
python -m pytest tests\ -q
```

`scripts\demo.py` alone walks all six scripted questions; `--only 3,4,5` runs a
subset and `--step` pauses between them.

### Rebuilding from source

```powershell
python retrieval\build_index.py     # re-embed the corpus  -> data/index/
python eval\run_eval.py --all       # 30 questions x 3 systems -> eval/results.csv
python eval\judge.py                # LLM judge 1-5         -> eval/judged.csv
python eval\charts.py               # figures               -> eval/figs/
python report\build_report.py       # the .docx, from those files
```

The report is generated from `eval/results.csv` and `eval/judged.csv` at build
time, so no number in it is typed by hand and it cannot drift from the
measurements.

---

## How it works

```
router ──docs──────────▶ retrieval ──┬────────────────▶ answer ──▶ verifier ──┬─▶ END
       ──tool──────────▶ tool ───────┘                                     │
       ──both──▶ retrieval ──▶ tool ───────────────────────────────────────┤
       ──out_of_scope──▶ refusal ───────────────────────────────────────────┴─ retry ─▶ answer
```

- **Router** (`agents/router.py`) — four routes, and a parse failure falls back to
  documentary search, because a wrong documentary route ends in an honest refusal
  while a wrong tool route silently drops the number the student asked for.
- **Retrieval** (`agents/retrieval.py`, `retrieval/index.py`) — rewrites the
  question, then cosine search over `all-MiniLM-L6-v2` embeddings in a flat FAISS
  index. A pure-Python BM25 backend (`RETRIEVER=bm25`) is kept as a fallback and
  as the comparison in the report: it scores 9/10 on the same retrieval test
  against 10/10 for embeddings.
- **Tools** (`agents/tool_agent.py`, `tools/`) — GPA, CGPA and date arithmetic in
  plain Python, so no number is ever left to the model.
- **Answer + verifier** (`agents/answer.py`, `agents/verifier.py`) — the answer is
  composed only from retrieved chunks and tool output; the verifier checks each
  claim against that evidence and returns unsupported drafts for regeneration.
  The two-retry cap is a property of the graph (`after_verify` in `graph.py`),
  not an instruction the model can ignore.

---

## Layout

| Path | Contents |
|---|---|
| `graph.py`, `state.py`, `config.py`, `llm.py` | the compiled state graph and its shared configuration |
| `agents/` | router, retrieval, tool, answer and verifier nodes |
| `retrieval/` | corpus loading, chunking, FAISS and BM25 backends, index build |
| `tools/` | GPA/CGPA and date calculators |
| `eval/` | test set, harness, judge, metrics, figures, results |
| `report/` | the report builder and the generated `.docx` |
| `tests/` | 23 tests: calculators, retrieval, and the tool-answer path |
| `data/raw/` | the 41 extracted documents, by category |
| `data/index/` | `chunks.json` and `faiss.index` |

`ROLES.md` records who owns which area and the handover points between them.
`PRESENTATION.md` is the 15-minute live walkthrough. `MASTER_CHECKLIST.md` tracks
each assignment requirement against the evidence for it.

---

## Limitations

- The corpus is institutional rather than campus-specific: FAST-NUCES publishes
  one handbook for all campuses, so a Lahore-only procedural detail may get an
  answer that is correct for the university but not specific to the campus.
- Query rewriting costs rank: R@1 falls from 56% to 44% against the retrieval-only
  baseline while R@3 stays at 94%.
- Reference answers were extracted automatically; seven of the ten that were
  checked by hand were defective and have been repaired, but the other twenty
  have not been examined.
- The evaluation ran against a free tier whose daily allowance was exhausted more
  than once, so the serving model changed part-way through. The harness now
  records the generator per row; the original run did not, and Section VIII of
  the report says so plainly.

---

## Not in this repository

- `.env` — holds the API key and is gitignored. Use `.env.example`.
- `data/raw/_source_pdfs/` — the downloaded university publications. The
  extracted text is committed, so the corpus and index are reproducible from
  `data/raw/*.txt` without redistributing the PDFs.
