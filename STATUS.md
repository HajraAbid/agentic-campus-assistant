# STATUS — Thu 3 Dec, 22:00

## Verified working

| Component | State | Evidence |
|---|---|---|
| LangGraph pipeline | ✅ runs end to end | all four nodes fire in order |
| Corpus | ✅ 32 documents → 32 chunks | `data/raw/{hajra,laiba,ayesha,horiya}/` |
| **Embedding index** | ✅ **FAISS + all-MiniLM-L6-v2 built** | `data/index/faiss.index` |
| Retrieval — FAISS | ✅ **10/10** smoke queries | `tests/test_retrieval.py` |
| Retrieval — BM25 | 9/10 (dev fallback only) | `RETRIEVER=bm25` |
| Calculators | ✅ 15/15 unit tests | `tests/test_tools.py` |
| Test set | ✅ 30 questions (18 doc / 8 tool / 4 OOS) | `eval/testset.jsonl` |
| Eval harness | ✅ 30 rows | `eval/results.csv` |
| Architecture figure | ✅ drawn from the real graph | `report/figures/architecture.png` |
| Report skeleton | ✅ sectioned, word-budgeted | `report/REPORT.md` |

## Measured — FAISS index, no LLM key

```
=== v3_full  (30 questions) ===
  recall@1       17/18 (94%)     was 16/18 (89%) on BM25
  recall@3       18/18 (100%)
  recall@5       18/18 (100%)
  tool accuracy  2/8  (25%)      router offline, tools never called
  refusal rate   0/4  (0%)       router offline, see below
```

## The finding worth putting in the paper

**Dense retrieval never returns nothing.** Cosine similarity always produces
top-k neighbours, so with FAISS every query — including *"what is the capital of
France"* — comes back with five chunks. BM25 returned empty for unrelated
queries, which made the system refuse *by accident* (refusal rate 3/4). On FAISS
that accidental safety net disappears and the refusal rate falls to 0/4.

That is not a regression, it is the architecture working as designed: **out-of-scope
handling is the Router's job, not retrieval's.** The router is the component that
must say "this is not a campus question" before the answer agent ever sees
retrieved text. Until the API key is in, the router always answers `docs`, which
is exactly why the refusal rate reads zero.

**Recommendation for Laiba/Hajra:** consider a minimum-similarity cutoff in
`retrieval/index.py` so retrieval can return an empty list for clearly unrelated
queries. It is a second line of defence. The tradeoff is that a badly chosen
threshold silently hurts recall — so measure it against the 18 document
questions before enabling it.

## Also measured: the embedding win

The `plagiarise` / `plagiarism` morphological gap is the single query BM25 misses
and FAISS catches. Reported recall@1 rose from 89% to 94% on that change alone.
This is a clean, quantified before/after for the failure-case section — not a
hypothesis, a measurement.

## Blocked on a person

| Blocker | Owner | Unblocks |
|---|---|---|
| **Groq API key** in `.env` | everyone | Router, tool selection, LLM answers, judge — all of it |
| **Real FAST-NU PDFs** | all four | Manual verification of 10 answers; honest failure analysis |

## Next

1. **Hajra** — paste key → `python eval/run_eval.py --all` → `python eval/judge.py` → `python eval/charts.py`
2. **Laiba** — replace placeholders per `data/raw/SOURCES.md`, rebuild index
3. **Ayesha** — review the router prompt; she must be able to defend it
4. **Horiya** — judge rubric into Appendix A; then results tables
5. **All** — write your report section against the budget in `report/REPORT.md`
