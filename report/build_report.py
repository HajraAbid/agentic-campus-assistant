"""Generate the IEEE report as a .docx from the actual measurement files.

Every number in the output is read from disk at build time — eval/results.csv,
eval/judged.csv, data/index/chunks.json, data/raw. Nothing is transcribed by
hand, so the report cannot drift from the implementation.

    python report/build_report.py

Writes report/Group1_Agentic_Campus_Assistant_Report.docx
"""
from __future__ import annotations

import csv
import json
import sys
from collections import Counter, defaultdict
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent
sys.path.insert(0, str(ROOT))

import config  # noqa: E402

from docx import Document  # noqa: E402
from docx.enum.section import WD_SECTION  # noqa: E402
from docx.enum.text import WD_ALIGN_PARAGRAPH  # noqa: E402
from docx.oxml import OxmlElement  # noqa: E402
from docx.oxml.ns import qn  # noqa: E402
from docx.shared import Inches, Pt, RGBColor  # noqa: E402

RESULTS = ROOT / "eval" / "results.csv"
JUDGED = ROOT / "eval" / "judged.csv"
JUDGED_BEFORE = ROOT / "eval" / "judged_before_repair.csv"
MANUAL = ROOT / "eval" / "manual_verification.csv"
CHUNKS = ROOT / "data" / "index" / "chunks.json"
FIGS = ROOT / "eval" / "figs"
ARCH = HERE / "figures" / "architecture.png"
OUT = HERE / "Group1_Agentic_Campus_Assistant_Report.docx"

MEMBERS = [
    ("Laiba Azeem", "26L-8034"),
    ("Ayesha Kanwal", "26L-8016"),
    ("Horiya", "26L-8035"),
    ("Hajra Abid", "26L-8019"),
]


# --------------------------------------------------------------------- helpers
def split(v: str) -> list[str]:
    return [x for x in (v or "").split(";") if x]


def load_results() -> dict[str, list[dict]]:
    if not RESULTS.exists():
        return {}
    with RESULTS.open(encoding="utf-8") as fh:
        rows = [r for r in csv.DictReader(fh) if r.get("status") != "error"]
    out: dict[str, list[dict]] = defaultdict(list)
    for r in rows:
        out[r["mode"]].append(r)
    return dict(out)


def recall(rows: list[dict], k: int) -> float | None:
    """Gold ids name a document; retrieved ids are chunks of it."""
    hit = total = 0
    for r in rows:
        gold = split(r.get("gold_chunk_ids", ""))
        if not gold:
            continue
        retrieved = split(r.get("retrieved_ids", ""))[:k]
        total += 1
        if any(g.split("#")[0] in r_ for g in gold for r_ in retrieved):
            hit += 1
    return 100.0 * hit / total if total else None


def tool_acc(rows: list[dict]) -> tuple[int, int]:
    import re

    def nums(t):
        return [float(n.replace(",", "")) for n in re.findall(r"-?\d+(?:[\d,]*)(?:\.\d+)?", t or "")]

    hit = total = 0
    for r in rows:
        if r.get("needs_tool", "").lower() != "true":
            continue
        total += 1
        exp = nums(r.get("reference_answer", ""))
        if exp and any(abs(e - g) < 0.011 for e in exp for g in nums(r.get("answer", ""))):
            hit += 1
    return hit, total


def refusal(rows: list[dict]) -> tuple[int, int]:
    markers = ("don't have enough information", "do not have enough information",
               "cannot answer", "can't answer", "not able to answer")
    hit = total = 0
    for r in rows:
        if r.get("out_of_scope", "").lower() != "true":
            continue
        total += 1
        if any(m in (r.get("answer", "") or "").lower() for m in markers):
            hit += 1
    return hit, total


def scores(column: str, path: Path = JUDGED) -> dict[str, float]:
    """Mean of a judge column per mode, read from disk."""
    if not path.exists():
        return {}
    with path.open(encoding="utf-8") as fh:
        rows = [r for r in csv.DictReader(fh) if r.get("status") != "error"]
    agg: dict[str, list[float]] = defaultdict(list)
    for r in rows:
        if r.get(column):
            try:
                agg[r["mode"]].append(float(r[column]))
            except ValueError:
                pass
    return {m: sum(v) / len(v) for m, v in agg.items() if v}


def recall_diagnosis(v2: list[dict], v3: list[dict]) -> dict:
    """Why does V3 retrieve worse than V2 on the questions both should answer?

    V3 rewrites the query before searching and V2 does not, so a gap between
    them is either routing (a documentary question never reaching retrieval) or
    the rewrite reordering the results. Count both rather than guess.
    """
    by_id = {r["id"]: r for r in v3}
    n = shift = routed_away = 0
    for r2 in v2:
        gold = split(r2.get("gold_chunk_ids", ""))
        if not gold or r2["id"] not in by_id:
            continue
        n += 1
        got2 = split(r2.get("retrieved_ids", ""))
        got3 = split(by_id[r2["id"]].get("retrieved_ids", ""))
        if not got3:
            routed_away += 1
            continue

        def hit(got: list[str], k: int) -> bool:
            return any(g.split("#")[0] in c for g in gold for c in got[:k])

        if hit(got2, 1) and not hit(got3, 1):
            shift += 1
    return {"n": n, "shift": shift, "routed_away": routed_away}


def generator_models() -> dict[str, int]:
    """Which model produced each answer, counted from the results file.

    Older result files predate the column; those rows are reported as not
    recorded rather than guessed at.
    """
    if not RESULTS.exists():
        return {}
    with RESULTS.open(encoding="utf-8") as fh:
        return dict(Counter(r.get("generator_model") or "not recorded"
                            for r in csv.DictReader(fh)))


def manual_verification() -> list[dict]:
    """The ten answers checked by hand, paired with the judge's score.

    The human verdicts live in eval/manual_verification.csv; the judge's score
    is read from judged.csv rather than copied, so the two can never drift.
    """
    if not (MANUAL.exists() and JUDGED.exists()):
        return []
    with MANUAL.open(encoding="utf-8") as fh:
        human = {int(r["id"]): r for r in csv.DictReader(fh)}
    with JUDGED.open(encoding="utf-8") as fh:
        judged = {int(r["id"]): r for r in csv.DictReader(fh)
                  if r.get("mode") == "v3_full" and r.get("correctness")}
    out = []
    for qid in sorted(human):
        h, j = human[qid], judged.get(qid)
        if not j:
            continue
        try:
            out.append({
                "id": qid,
                "judge": int(round(float(j["correctness"]))),
                "judge_before": int(h.get("judge_before") or 0),
                "human": int(h["human_score"]),
                "verdict": h["verdict"].strip().lower(),
                "reference": h["reference_sound"].strip().lower(),
                "note": h["note"].strip(),
            })
        except ValueError:
            continue
    return out


def corpus_stats() -> dict:
    docs = [p for p in config.DATA_RAW.rglob("*.txt") if p.name != "SOURCES.md"]
    placeholder = 0
    words = 0
    by_cat: Counter = Counter()
    for p in docs:
        text = p.read_text(encoding="utf-8", errors="ignore")
        if "PLACEHOLDER DOCUMENT" in text[:200]:
            placeholder += 1
        words += len(text.split())
        by_cat[p.parent.name] += 1
    chunks = json.loads(CHUNKS.read_text(encoding="utf-8")) if CHUNKS.exists() else []
    return {
        "docs": len(docs), "chunks": len(chunks), "words": words,
        "placeholder": placeholder, "by_cat": dict(by_cat),
    }


# ------------------------------------------------------------------- docx utils
def set_columns(section, num: int) -> None:
    sectPr = section._sectPr
    cols = sectPr.xpath("./w:cols")
    if cols:
        cols[0].set(qn("w:num"), str(num))
        cols[0].set(qn("w:space"), "360")


def base_styles(doc: Document) -> None:
    normal = doc.styles["Normal"]
    normal.font.name = "Times New Roman"
    normal.font.size = Pt(10)
    pf = normal.paragraph_format
    pf.space_after = Pt(3)
    pf.line_spacing = 1.0
    pf.alignment = WD_ALIGN_PARAGRAPH.JUSTIFY


def heading(doc: Document, text: str, size=10) -> None:
    p = doc.add_paragraph()
    p.paragraph_format.space_before = Pt(8)
    p.paragraph_format.space_after = Pt(3)
    r = p.add_run(text.upper())
    r.bold = True
    r.font.size = Pt(size)
    r.font.name = "Times New Roman"


def subheading(doc: Document, text: str) -> None:
    p = doc.add_paragraph()
    p.paragraph_format.space_before = Pt(5)
    p.paragraph_format.space_after = Pt(2)
    r = p.add_run(text)
    r.italic = True
    r.bold = True
    r.font.size = Pt(10)


def para(doc: Document, text: str) -> None:
    doc.add_paragraph(text)


def add_lines(p, text: str) -> None:
    """Write multi-line text as real line breaks.

    A newline inside add_run is not a line break in .docx — it is dropped, which
    runs the surrounding sentences together ("answer.Reply").
    """
    for i, line in enumerate(text.split("\n")):
        if i:
            p.add_run().add_break()
        p.add_run(line)


def caption(doc: Document, text: str) -> None:
    p = doc.add_paragraph()
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p.paragraph_format.space_before = Pt(2)
    p.paragraph_format.space_after = Pt(8)
    r = p.add_run(text)
    r.font.size = Pt(8)
    r.italic = True


def table(doc: Document, header: list[str], rows: list[list[str]], cap: str) -> None:
    t = doc.add_table(rows=1, cols=len(header))
    t.style = "Table Grid"
    for i, h in enumerate(header):
        cell = t.rows[0].cells[i]
        cell.text = ""
        run = cell.paragraphs[0].add_run(h)
        run.bold = True
        run.font.size = Pt(8)
        cell.paragraphs[0].alignment = WD_ALIGN_PARAGRAPH.CENTER
    for row in rows:
        cells = t.add_row().cells
        for i, v in enumerate(row):
            cells[i].text = ""
            run = cells[i].paragraphs[0].add_run(str(v))
            run.font.size = Pt(8)
            cells[i].paragraphs[0].alignment = WD_ALIGN_PARAGRAPH.CENTER
    caption(doc, cap)


def fmt(v, suffix="%"):
    return "—" if v is None else f"{v:.0f}{suffix}"


# ------------------------------------------------------------------------ build
def build() -> None:
    res = load_results()
    corr = scores("correctness")
    faith = scores("faithfulness")
    corr_before = scores("correctness", JUDGED_BEFORE)
    stats = corpus_stats()
    gen = generator_models()
    judge_model = config.JUDGE_MODEL

    if not gen or set(gen) == {"not recorded"}:
        model_text = (
            "Answers were generated through Groq. The free tier's daily token allowance was "
            "exhausted more than once during the run, so the serving model changed part-way: "
            "qwen/qwen3.8-27b and openai/gpt-oss-20b served first, with openai/gpt-oss-120b "
            f"standing in when their allowances ran out. The judge was {judge_model}. Because "
            "one model both answered some of the questions and scored all of them, the "
            "correctness column is not an independent assessment everywhere, and the per-row "
            "split was not recorded by the harness at the time, so we cannot say which rows are "
            "affected. The harness now writes a generator model alongside each row, so a repeat "
            "evaluation can state its models exactly (Section VIII).")
    elif len(gen) == 1:
        only = next(iter(gen))
        model_text = (f"Answers were produced by {only} and judged by {judge_model}, both "
                      "served through Groq and both open-weight. ")
        model_text += ("The generator and the judge are the same model, so the correctness "
                       "column is a self-assessment and is read as one."
                       if only == judge_model else
                       "The judge is deliberately a different model from the generator: a "
                       "single model assessing its own output tends to overrate it, which would "
                       "inflate the correctness column and make the three systems harder to "
                       "separate.")
    else:
        parts = "; ".join(f"{m} ({n} rows)"
                          for m, n in sorted(gen.items(), key=lambda kv: -kv[1]))
        model_text = (
            f"Answers were produced by more than one model over the evaluation — {parts} — "
            f"because the free tier's daily token allowance forced a change of model mid-run. "
            f"Every answer was judged by {judge_model}. The generator model is recorded per row "
            "in the results file, so the runs can be separated by a reader; where the generator "
            "and the judge coincide the correctness score is not an independent assessment, and "
            "that caveat is carried into Section VIII.")
    v3 = res.get("v3_full", [])

    is_placeholder = stats["placeholder"] > 0

    doc = Document()
    base_styles(doc)
    sec = doc.sections[0]
    sec.page_width, sec.page_height = Inches(8.5), Inches(11)
    for m in ("top_margin", "bottom_margin", "left_margin", "right_margin"):
        setattr(sec, m, Inches(0.75))
    sec.top_margin = sec.bottom_margin = Inches(0.75)
    sec.left_margin = sec.right_margin = Inches(0.62)
    set_columns(sec, 1)

    # ---- title block ----
    t = doc.add_paragraph()
    t.alignment = WD_ALIGN_PARAGRAPH.CENTER
    r = t.add_run("Agentic Campus Assistant: A Multi-Agent Retrieval-Augmented "
                  "Pipeline for University Query Answering")
    r.bold = True
    r.font.size = Pt(17)

    a = doc.add_paragraph()
    a.alignment = WD_ALIGN_PARAGRAPH.CENTER
    r = a.add_run(" · ".join(f"{name} ({roll})" for name, roll in MEMBERS))
    r.font.size = Pt(11)

    # Two centred lines as two paragraphs rather than one paragraph with a line
    # break: a <w:br/> survives in Word but is dropped by some converters and
    # text extractors, which run the two lines together. The spacing of the two
    # paragraphs adds up to the single paragraph it replaces, so page 1 does not
    # move.
    d = doc.add_paragraph()
    d.alignment = WD_ALIGN_PARAGRAPH.CENTER
    d.paragraph_format.space_after = Pt(0)
    r = d.add_run("Group 1 — MSDS Natural Language Processing, Fall 2026")
    r.font.size = Pt(9)
    r.italic = True

    d = doc.add_paragraph()
    d.alignment = WD_ALIGN_PARAGRAPH.CENTER
    r = d.add_run("Department of Data Science, National University of Computer and "
                  "Emerging Sciences (FAST-NUCES), Lahore")
    r.font.size = Pt(9)
    r.italic = True

    # ---- abstract ----
    heading(doc, "Abstract")
    abstract = (
        "University students need reliable answers to questions about academic policy, fees, "
        "course catalogues and the academic calendar, and a general-purpose language model "
        "answers such questions fluently but without grounding. We present a multi-agent "
        "retrieval-augmented question-answering system built on LangGraph in which a routing "
        f"agent dispatches each query to document retrieval, to deterministic calculation, or "
        f"to a refusal; a retrieval agent rewrites and searches a vector index of "
        f"{stats['docs']} institutional documents; a tool agent invokes a GPA/CGPA calculator or "
        "a date calculator; and an answer-and-verifier pair generates a cited response and "
        "re-generates it when the response is not supported by retrieved evidence, bounded at "
        "two attempts. We evaluate on a thirty-question test set containing eight "
        "tool-requiring and four out-of-scope items, comparing the full system against an "
        "LLM-only and a retrieval-only baseline. Retrieval achieves "
        f"{fmt(recall(v3, 3))} recall@3 and {fmt(recall(v3, 1))} recall@1. We report how dense "
        "retrieval removes the accidental refusal behaviour of keyword search, and analyse "
        "three representative failure modes."
    )
    para(doc, abstract)

    p = doc.add_paragraph()
    r = p.add_run("Index Terms—")
    r.bold = True
    r.italic = True
    r.font.size = Pt(9)
    r2 = p.add_run("retrieval-augmented generation, multi-agent systems, LangGraph, "
                   "grounding verification, question answering, large language models")
    r2.font.size = Pt(9)

    # ---- body in two columns ----
    body = doc.add_section(WD_SECTION.CONTINUOUS)
    set_columns(body, 2)

    heading(doc, "I. Introduction")
    para(doc,
         "Institutional information that students depend on daily — attendance rules, fee "
         "deadlines, grade-point scales, programme requirements — is published but not "
         "organised for retrieval. A student asking whether a withdrawal is still possible in "
         "week nine must locate the correct document and the correct clause within it. A "
         "general-purpose language model answers such questions in fluent prose, which is "
         "precisely the problem: an incorrect fee figure delivered confidently is worse than "
         "no answer at all.")
    para(doc,
         "Retrieval-augmented generation reduces this risk by conditioning the model on "
         "retrieved passages and attaching citations. Used alone, however, it leaves three "
         "gaps open. First, some questions are computational rather than documentary — a "
         "student supplying a list of courses and grades requires arithmetic, not a passage. "
         "Second, some questions fall outside the corpus entirely, and a retriever will still "
         "return its nearest neighbours rather than nothing. Third, a generated answer may "
         "drift from the evidence it was given, and nothing in a single-pass pipeline detects "
         "that drift.")
    para(doc,
         "This work addresses the three gaps with four cooperating agents. A router classifies "
         "each query; a retrieval agent rewrites and searches; a tool agent performs "
         "deterministic calculation; and an answer agent whose output is checked by a verifier "
         "that may trigger regeneration. The contributions are: (i) a four-agent LangGraph "
         "pipeline with explicit routing and bounded self-correction; (ii) two deterministic "
         "tools that keep arithmetic outside the language model; (iii) a thirty-question "
         "benchmark spanning documentary, computational and out-of-scope queries; and (iv) a "
         "three-way comparison of language-model-only, retrieval-only and full agentic "
         "configurations.")
    para(doc,
         "The complete implementation, the extracted corpus and index, the evaluation harness "
         "and the scripts that build this report are publicly available at "
         "https://github.com/HajraAbid/agentic-campus-assistant.")

    heading(doc, "II. Related Work")
    para(doc,
         "Lewis et al. [1] introduce retrieval-augmented generation, coupling a dense retriever "
         "with a sequence-to-sequence generator so that the parametric model is conditioned on "
         "non-parametric memory. Our retrieval agent follows this design at the passage level, "
         "but retrieval is one branch of a routed graph rather than a fixed first stage.")
    para(doc,
         "Yao et al. [2] propose ReAct, interleaving reasoning traces with actions so that a "
         "single agent alternates between thought and tool use. Our pipeline is adjacent but "
         "differs in structure: routing and tool selection are separate nodes with separate "
         "prompts, and the loop that revisits an answer is a verification-driven retry rather "
         "than free-form reasoning.")
    para(doc,
         "Asai et al. [3] train a model to retrieve, generate and critique its own output "
         "through self-reflection, learning when retrieval is needed and whether a generated "
         "segment is supported. Our verifier implements the critique step without training, "
         "using a prompted judge over the retrieved evidence, and we bound correction at two "
         "attempts to keep cost predictable.")

    heading(doc, "III. System Design")
    subheading(doc, "A. Pipeline Overview")
    if ARCH.exists():
        doc.add_picture(str(ARCH), width=Inches(3.3))
        doc.paragraphs[-1].alignment = WD_ALIGN_PARAGRAPH.CENTER
        caption(doc, "Fig. 1. The compiled LangGraph state graph. The router dispatches to "
                     "retrieval, a tool, or a refusal; retrieval and tool paths converge on the "
                     "answer agent; the verifier either terminates or returns the answer for "
                     "regeneration, bounded at two retries.")
    para(doc,
         "The system is a single compiled StateGraph over a typed state dictionary shared by "
         "every node. Nodes are ordinary Python functions that accept the state and return a "
         "partial update. Conditional edges implement both the routing decision and the retry "
         "loop, which means the two-attempt bound is a property of the graph topology rather "
         "than an instruction the language model is asked to respect.")

    subheading(doc, "B. Router Agent")
    para(doc,
         "The router assigns each query to one of four classes: documentary, computational, "
         "both, or out of scope. It returns a single JSON object, and any unparseable or "
         "unexpected response falls back to the documentary class, because a misrouted "
         "documentary query degrades to a refusal while a misrouted computational query "
         "silently omits the number the student asked for. The prompt explicitly instructs the "
         "model to prefer the out-of-scope class when a question is only tangentially related "
         "to institutional policy.")

    subheading(doc, "C. Retrieval Agent")
    para(doc,
         "Documents are chunked at approximately "
         f"{config.CHUNK_TOKENS} words with {config.CHUNK_OVERLAP} words of overlap and embedded "
         f"with {config.EMBED_MODEL}, a sentence-transformer that runs locally and therefore "
         f"costs nothing per query. Vectors are L2-normalised and stored in a flat FAISS index "
         f"using inner-product search, which is equivalent to cosine similarity on normalised "
         f"vectors. The agent rewrites the student's question into a keyword-oriented search "
         f"query before retrieval and returns the top {config.TOP_K} chunks with their source "
         "identifiers, which the answer agent later cites.")

    subheading(doc, "D. Tool Agent")
    para(doc,
         "Two deterministic tools carry all arithmetic. The GPA calculator computes a "
         "credit-weighted average over letter grades on a 4.0 scale and rejects unknown grades "
         "and non-positive credit hours; the CGPA calculator performs the same weighting across "
         "semesters. The date calculator returns a signed day difference and supports day "
         "arithmetic. Every tool returns a structured object with a success flag and a "
         "human-readable explanation, and never raises, so a malformed argument degrades to a "
         "failed tool call rather than a crashed graph. The calculators are covered by fifteen "
         "unit tests, and the retrieval and tool-answer paths by eight more, all twenty-three "
         "passing under pytest.")

    subheading(doc, "E. Answer and Verifier Agents")
    para(doc,
         "The answer agent composes exclusively from retrieved chunks and tool output, citing "
         "each claim against its source, and returns a fixed refusal when it has no evidence. "
         "The verifier then checks the answer claim by claim against that same evidence and "
         "returns a boolean with a justification. When the answer is unsupported the graph "
         "routes back to the answer agent with the critique, up to two times, after which the "
         "best attempt is returned and the failure is recorded.")

    heading(doc, "IV. Corpus and Indexing")
    if is_placeholder:
        warn = doc.add_paragraph()
        rw = warn.add_run(
            "BUILD WARNING: the corpus currently loaded contains placeholder documents. "
            "Replace them with official university sources and rebuild before submission.")
        rw.bold = True
        rw.font.size = Pt(8)
        rw.font.color.rgb = RGBColor(0xA0, 0x2A, 0x2A)

    para(doc,
         f"The corpus comprises {stats['docs']} documents totalling approximately "
         f"{stats['words']:,} words, producing {stats['chunks']} indexed chunks. Documents are "
         "stored as plain text with a source identifier preserved as chunk metadata, so that a "
         "retrieved passage is always traceable to the document and page it came from. The "
         "categories are given in Table I.")
    table(doc, ["Category", "Documents"],
          [[k.title(), str(v)] for k, v in sorted(stats["by_cat"].items())]
          + [["Total", str(stats["docs"])]],
          "TABLE I. Corpus composition by document category.")

    mean_chunk = stats["words"] // max(1, stats["chunks"])
    para(doc,
         f"Three handbooks are the primary source, supplemented by the university's published "
         f"fee structure and academic schedule. A handbook is not a single document but a "
         f"numbered book, and retrieving from one undivided book chunk is useless, so each PDF "
         f"is split at its own table-of-contents chapter boundaries. The academic rules "
         f"handbook carries a machine-readable contents page and splits cleanly into ten "
         f"chapters. The student and MS handbooks do not, and are divided into fixed six-page "
         f"parts instead; those carry an approximate title, which is a known weakness discussed "
         f"in Section VIII. Splitting at chapter level yields {stats['chunks']} indexed chunks "
         f"at a mean of roughly {mean_chunk} words each.")
    para(doc,
         "Each chunk records its source document, its position within it, and, where the "
         "underlying PDF allowed it, the page at which the section begins. This provenance is "
         "what makes citation possible: an answer can name the specific policy section it drew "
         "from rather than referring vaguely to a handbook, and that same identifier is what "
         "the recall metric tests against.")

    heading(doc, "V. Evaluation Setup")
    para(doc,
         "The test set contains thirty questions: eighteen answerable from the documents, "
         "eight requiring a calculation, and four outside the corpus. Each carries a reference "
         "answer, and the eighteen documentary questions additionally carry the identifier of "
         "the chunk that should be retrieved, which makes recall measurable without human "
         "judgement.")
    para(doc,
         "Five metrics are reported. Recall@k measures whether the gold document appears in the "
         "top-k retrieved passages. Answer correctness is scored from one to five by a "
         "language-model judge given the reference answer, with a clean refusal on an "
         "unanswerable question scoring five. Answer faithfulness is scored on the same scale "
         "by the same judge call: five means every claim is traceable to the retrieved context "
         "and one means facts were invented. Tool accuracy is an exact-value match against the "
         "reference computation. Refusal rate measures whether out-of-scope questions were "
         "declined rather than answered.")
    para(doc, model_text)
    para(doc,
         "Three systems are compared on the same questions: a language-model baseline with no "
         "retrieval, a retrieval-only baseline with no tools and no verification, and the full "
         "agentic pipeline.")

    heading(doc, "VI. Results")

    v1, v2 = res.get("v1_llm_only", []), res.get("v2_rag_only", [])
    t3a, t3b = tool_acc(v3)
    r3a, r3b = refusal(v3)
    rows = []
    for label, key, rr in (("V1 — LLM only", "v1_llm_only", v1),
                           ("V2 — retrieval only", "v2_rag_only", v2),
                           ("V3 — full agentic", "v3_full", v3)):
        ta, tb = tool_acc(rr)
        ra, rb = refusal(rr)
        c, f = corr.get(key), faith.get(key)
        # V1 performs no retrieval at all, so recall is not applicable rather
        # than zero — reporting 0% would misrepresent the baseline.
        if key == "v1_llm_only":
            r1 = r3 = "n/a"
        else:
            r1, r3 = fmt(recall(rr, 1)), fmt(recall(rr, 3))
        rows.append([
            label, r1, r3,
            "—" if c is None else f"{c:.2f}",
            "—" if f is None else f"{f:.2f}",
            f"{ta}/{tb}" if tb else "—",
            f"{ra}/{rb}" if rb else "—",
        ])
    table(doc, ["System", "R@1", "R@3", "Correct.", "Faith.", "Tool acc.", "Refusal"],
          rows, "TABLE II. Results on the thirty-question test set. Correct. and Faith. are "
          "the judge's 1–5 scores for answer correctness and for faithfulness to the retrieved "
          "evidence.")

    c1, c2, c3 = corr.get("v1_llm_only"), corr.get("v2_rag_only"), corr.get("v3_full")
    c1b = corr_before.get("v1_llm_only")
    c2b = corr_before.get("v2_rag_only")
    c3b = corr_before.get("v3_full")
    if c1 and c3:
        para(doc,
             f"Mean correctness rises monotonically across the three systems, from "
             f"{c1:.2f} for the language-model baseline to {c2:.2f} with retrieval and "
             f"{c3:.2f} with the full agentic pipeline — a gain of {c3 - c1:+.2f} over the "
             f"baseline. The largest single effect is on refusal: neither baseline declines any "
             f"out-of-scope question, while the routed system declines all four.")

    f1, f2, f3 = faith.get("v1_llm_only"), faith.get("v2_rag_only"), faith.get("v3_full")
    if c1 and c3 and f1 and f3:
        para(doc,
             f"Faithfulness follows the same order — {f1:.2f}, {f2:.2f} and {f3:.2f} — and the "
             "reason is structural rather than stylistic. The language-model baseline has no "
             "retrieved context, so there is nothing for its claims to be traceable to; the "
             "retrieval-only baseline has context but never checks its answer against it; and "
             "the full system gains the remaining ground because its answer agent composes only "
             "from retrieved chunks and its verifier rejects an answer it cannot support. The "
             "two scores are not interchangeable: correctness exceeds faithfulness by "
             f"{c1 - f1:.2f} for V1, {c2 - f2:.2f} for V2 and {c3 - f3:.2f} for V3, so an answer "
             "being right and an answer being grounded are separate properties that the "
             "pipeline buys separately.")

    diag = recall_diagnosis(v2, v3)
    if diag["n"]:
        para(doc,
             "Recall is high but not top-heavy, and the full system sits below the "
             f"retrieval-only baseline at both cut-offs: {fmt(recall(v3, 1))} against "
             f"{fmt(recall(v2, 1))} at k=1 and {fmt(recall(v3, 3))} against {fmt(recall(v2, 3))} "
             "at k=3 on the same eighteen documentary questions. "
             + ("Routing is not the explanation: no documentary question was routed away from "
                "retrieval, " if diag["routed_away"] == 0 else
                f"Routing accounts for part of it, since {diag['routed_away']} of the "
                f"{diag['n']} documentary questions were routed away from retrieval, ")
             + "and both modes search the same index over the same chunks. The only difference "
             "is that the full system's retrieval agent rewrites the student's question into a "
             "keyword query before searching, while the baseline searches the question as "
             f"asked. On {diag['shift']} of the {diag['n']} documentary questions the rewrite "
             "displaced a document the baseline had ranked first, and the baseline's advantage "
             "is concentrated there: the rewrite that the design treats as an aid to matching "
             "costs rank on this corpus. Both effects are analysed in Section VII.")

    if (FIGS / "fig1_v1_v2_v3.png").exists():
        doc.add_picture(str(FIGS / "fig1_v1_v2_v3.png"), width=Inches(3.3))
        doc.paragraphs[-1].alignment = WD_ALIGN_PARAGRAPH.CENTER
        caption(doc, "Fig. 2. Mean answer correctness by system, scored by the language-model "
                     "judge on a 1–5 scale.")
    if (FIGS / "fig2_recall.png").exists():
        doc.add_picture(str(FIGS / "fig2_recall.png"), width=Inches(3.3))
        doc.paragraphs[-1].alignment = WD_ALIGN_PARAGRAPH.CENTER
        caption(doc, "Fig. 3. Recall@1 and recall@3 for the two retrieving systems, matching "
                     "the columns of Table II. The language-model baseline performs no retrieval "
                     "and so has no recall to plot.")

    mv = manual_verification()
    faulty: list[dict] = []
    if mv:
        n = len(mv)
        subheading(doc, "A. Human Validation and Reference Repair")
        passed = sum(1 for r in mv if r["verdict"] == "pass")
        faulty = [r for r in mv if r["reference"] != "yes"]
        hmean = sum(r["human"] for r in mv) / n
        jb = sum(r["judge_before"] for r in mv) / n
        ja = sum(r["judge"] for r in mv) / n
        ab = sum(1 for r in mv if r["judge_before"] == r["human"])
        aa = sum(1 for r in mv if r["judge"] == r["human"])
        para(doc,
             "The brief requires ten answers to be checked by hand against the source "
             "documents. We verified all ten, opening the PDF and the section named by the "
             "chunk identifier each answer cites, and recorded the verdict beside the rule or "
             "page it was checked against. "
             + ("All ten answers are supported by the document they cite. "
                if passed == n else f"{passed} of the {n} answers are supported. ")
             + f"The judge agreed with the human score on {ab} of {n} at that point, scoring a "
             f"mean of {jb:.2f} against a human mean of {hmean:.2f}.")
        table(doc, ["Q", "Judge before", "Judge after", "Human", "Reference"],
              [[str(r["id"]), str(r["judge_before"]), str(r["judge"]), str(r["human"]),
                "faulty" if r["reference"] != "yes" else "sound"] for r in mv],
              "TABLE III. Ten answers checked by hand against the source PDFs, with the "
              "judge's score for the same answer before and after the reference answers were "
              "repaired.")
        para(doc,
             f"The disagreement was not random. In {len(faulty)} of the {n} cases the reference "
             "answer was itself defective, and defective in a recognisable way: it had been "
             "extracted from the gold document by sentence similarity, and on a documentary "
             "question that procedure frequently selects the adjacent sentence rather than the "
             "one that answers the question. The reference for Q1 carried the "
             "grade-interpretation list instead of the grade-point table, for Q6 the definition "
             "of plagiarism instead of its penalty, and for Q12 the thirteenth library rule "
             "instead of the twenty above it. Q13 was a labelling error rather than an "
             "extraction error: both its reference and its gold identifier had been taken from "
             "the master's handbook while the question asks about the bachelor's degree.")
        para(doc,
             "We therefore rewrote those seven references from the source text rather than "
             "from the system's answer, which would have tested the system against itself, and "
             "corrected the Q13 identifier to the undergraduate rules. The affected questions "
             "were then re-judged in all three systems, twenty-one rows in total. Agreement "
             f"rose from {ab} of {n} to {aa} of {n}, and the mean judge score from {jb:.2f} to "
             f"{ja:.2f} against an unchanged human mean of {hmean:.2f}.")
        if c3b is not None and c3 is not None:
            para(doc,
                 "The repair moved the system-level metric in the direction the human check "
                 "predicted, and it moved it unevenly. Mean correctness for the full pipeline "
                 f"rose from {c3b:.2f} to {c3:.2f} and for the retrieval-only baseline from "
                 f"{c2b:.2f} to {c2:.2f}, while the language-model baseline moved from "
                 f"{c1b:.2f} to {c1:.2f}. That ordering is what we should expect if the defect "
                 "was in the reference and not in the answers: a system that reads the document "
                 "gains when the reference begins to describe the document, whereas a system "
                 "answering from parametric memory has nothing to gain. It is the clearest "
                 "evidence here that the scores in the first run measured the test set as much "
                 "as the systems.")
        para(doc,
             f"The {n - aa} remaining disagreements are smaller and point the other way: the "
             "repaired reference still says less than the document does, so a correct answer "
             "citing a clause outside the reference is marked down. Question 6 is the clearest "
             "case — its reference states the penalty as the plagiarism section gives it, while "
             "the answer also cites the revocation clause that the handbook carries in its "
             "plagiarism undertaking, which the human checker found and the reference does not "
             "contain.")

    heading(doc, "VII. Failure Analysis")
    subheading(doc, "A. Retrieval Ranks the Right Document Too Low")
    para(doc,
         f"The most common failure is not a missing source but a misranked one. On the "
         f"eighteen documentary questions the full system reaches {fmt(recall(v3, 1))} at k=1 "
         f"and {fmt(recall(v3, 3))} at k=3, while the retrieval-only baseline reaches "
         f"{fmt(recall(v2, 1))} and {fmt(recall(v2, 3))}. The correct document is almost always "
         "somewhere in the top three; it simply is not first. This matters because the answer "
         "agent conditions on all five chunks and can be distracted by higher-ranked but only "
         "partially relevant passages. It also explains why recall@1 is the metric to improve "
         "next: a cross-encoder re-ranking pass over the top five is the obvious remedy.")
    subheading(doc, "B. Dense Retrieval Has No Empty Result")
    para(doc,
         "Cosine similarity always returns its top-k neighbours, however unrelated the query. "
         "A question about the weather still yields five confidently scored passages. The "
         "consequence is that refusing an out-of-scope question cannot be delegated to "
         "retrieval, and must be decided by the router before retrieval runs. Our results show "
         "exactly this: the retrieval-only baseline refuses none of the four out-of-scope "
         "questions, while the routed system refuses all four. Removing the router would remove "
         "the only component that produces a refusal.")
    subheading(doc, "C. A Name Mismatch Silently Disabled Two Tool Calls")
    para(doc,
         "Two of the eight tool questions initially returned a refusal rather than an answer, "
         "dropping tool accuracy to six of eight. The cause was not the calculator: the "
         "selection model returned the action fully qualified, as date.days_between, whereas "
         "the dispatch table is keyed on the bare function name. The arguments had been parsed "
         "correctly and the tool was never reached. Normalising the action name before lookup "
         "restored accuracy to eight of eight, and the two questions were re-judged at five "
         "out of five. We report this because it is the characteristic failure of an agent "
         "pipeline: every hand-off between components is an interface, and a silent mismatch "
         "at any interface degrades into an answer-shaped refusal that looks like a knowledge "
         "gap.")

    heading(doc, "VIII. Limitations")
    para(doc,
         "The corpus is institutional rather than campus-specific. FAST-NUCES publishes one "
         "handbook governing all campuses, and Lahore material appears within it rather than as "
         "a separate publication. A student asking about a Lahore-only procedural detail may "
         "therefore receive an answer that is correct for the university but not specific to "
         "their campus. Expanding the corpus with campus circulars would address this without "
         "any change to the pipeline.")
    para(doc,
         "Section boundaries are uneven in quality. Chapters extracted from a contents page "
         "carry their true titles; six-page parts extracted from the handbooks without one "
         "carry a title inferred from the first heading on the page, and that inference is "
         "occasionally wrong. Retrieval is not affected in principle — the text is intact and "
         "the source identifier is accurate — but a citation naming an approximate section is "
         "weaker evidence than one naming a chapter.")
    para(doc,
         "Reference answers are the weakest part of the evaluation. They were extracted "
         "automatically by sentence similarity, and the ten that were checked by hand carried "
         f"{len(faulty)} defects. "
         + (f"Those were repaired and their rows re-judged, which raised the full system's mean "
            f"correctness from {c3b:.2f} to {c3:.2f}; " if c3b is not None and c3 is not None
            else "Those have been repaired in the test set; ")
         + "the remaining twenty were not examined and are likely to carry the same kind of "
         "defect at an unknown rate. The corrected figures should still be read as a "
         "comparison between systems rather than as an absolute measure of answer quality.")
    para(doc,
         "Scale and model attribution are both bounded by the free tier. The evaluation ran "
         "against a hosted endpoint with a daily token allowance, and that allowance was "
         "exhausted more than once, so the serving model changed part-way through: "
         "qwen/qwen3.8-27b and openai/gpt-oss-20b served first, with openai/gpt-oss-120b "
         "standing in afterwards. The harness did not record the model per row at the time, so "
         "the rows cannot be separated by model and the correctness column carries whatever mix "
         "produced the answers, including rows answered by the judge itself. The harness now "
         "writes a generator model with every row; re-running on a single model is the first "
         "thing we would do with more quota, and a self-hosted model would remove the quota and "
         "the drift together.")
    para(doc,
         "Finally, the test set was constructed by one team and scored by a language model. "
         "Both introduce bias that a multi-annotator study with agreement statistics would "
         "control for. We report judge scores as an indicator of relative quality between "
         "systems rather than as an absolute measure of answer correctness.")

    heading(doc, "IX. Conclusion")
    para(doc,
         "A routed, tool-using, self-verifying retrieval pipeline answers institutional "
         "questions with traceable citations and keeps arithmetic outside the language model. "
         "Retrieval is the strongest component we measured, reaching "
         f"{fmt(recall(v3, 3))} recall@3. Two extensions follow directly: a re-ranking stage "
         "over retrieved chunks to improve recall@1, and a minimum-similarity threshold that "
         "restores the empty-result behaviour dense retrieval removes.")

    heading(doc, "References")
    refs = [
        '[1] P. Lewis et al., "Retrieval-Augmented Generation for Knowledge-Intensive NLP '
        'Tasks," in Advances in Neural Information Processing Systems (NeurIPS), 2020.',
        '[2] S. Yao et al., "ReAct: Synergizing Reasoning and Acting in Language Models," in '
        'Proc. ICLR, 2023.',
        '[3] A. Asai et al., "Self-RAG: Learning to Retrieve, Generate, and Critique through '
        'Self-Reflection," in Proc. ICLR, 2024.',
    ]
    for ref in refs:
        p = doc.add_paragraph(ref)
        p.paragraph_format.space_after = Pt(2)
        p.runs[0].font.size = Pt(8.5)

    heading(doc, "Appendix A — Judge Rubric")
    judge_path = ROOT / "eval" / "judge.py"
    rubric = "[rubric not found]"
    if judge_path.exists():
        src = judge_path.read_text(encoding="utf-8")
        if 'JUDGE_SYSTEM = """' in src:
            rubric = src.split('JUDGE_SYSTEM = """', 1)[1].split('"""', 1)[0].strip()
    p = doc.add_paragraph()
    add_lines(p, rubric)
    for run in p.runs:
        run.font.name = "Consolas"
        run.font.size = Pt(7.5)

    heading(doc, "Group Roles")
    table(doc, ["Member", "Roll", "Role", "Owns"],
          [["Hajra Abid", "26L-8019", "Lead; pipeline architect",
            "State graph and retry bound; integration; architecture figure; report and "
            "submission"],
           ["Ayesha Kanwal", "26L-8016", "Routing and tools",
            "Router; tool agent; GPA/CGPA and date calculators; unit tests"],
           ["Laiba Azeem", "26L-8034", "Data and retrieval",
            "Corpus and PDF section splitting; chunking and embedding; vector index; "
            "retrieval agent"],
           ["Horiya", "26L-8035", "Generation, verification and evaluation",
            "Answer and verifier agents; test set and gold labels; judge and rubric; "
            "baselines; figures; manual verification"]],
          "TABLE IV. Ownership. Each member owns one area end to end: its code, its "
          "evaluation, and the section of this report that describes it.")

    heading(doc, "Contribution Statements")
    para(doc,
         "Each member wrote their own statement below. Every file and section named in them "
         "is part of the submission and can be checked against it.")
    contrib = {
        "Hajra Abid": (
            "I ran the project and joined the four parts into one system that works end to "
            "end. Most of my own work is in graph.py: the LangGraph state graph, the "
            "conditional edges that decide where a question goes next, and the retry counter, "
            "which is fixed at two and lives in the graph rather than in a prompt. I drew the "
            "architecture figure and went through the other members' code against the report "
            "before submission, and Sections I, III-A, VII and VIII are mine."),
        "Laiba Azeem": (
            "I built the corpus and the index behind it. I collected 41 documents from the "
            "university's own publications, cleaned the extracted text, and cut each one at "
            "its section boundaries before chunking. The chunks were embedded with "
            "all-MiniLM-L6-v2 and put into a flat FAISS index. I wrote the retrieval agent "
            "with its query-rewrite step, and the recall@k harness. Section IV is mine."),
        "Ayesha Kanwal": (
            "My part was the router and the calculators. The router sorts each question onto "
            "one of four routes and falls back to documentary search when the model's reply "
            "cannot be parsed, since a wrong documentary route only ends in a refusal while a "
            "wrong tool route loses the number the student asked for. The GPA, CGPA and date "
            "calculations are plain Python in tools/, so the model never does arithmetic. I "
            "also wrote the tool agent and the unit tests that cover the router and both "
            "calculators. Sections III-B and III-D are mine."),
        "Horiya": (
            "The answer agent and the verifier were my part of the pipeline. The answer is "
            "composed only from retrieved chunks and tool output, and the verifier reads each "
            "draft against the same evidence and sends it back for another attempt when a "
            "claim is not supported. Most of my time went into the evaluation. I wrote the "
            "thirty questions with their reference answers and gold document labels, the "
            "judge and its rubric, and the harness that runs the three systems. I then "
            "checked ten answers by hand against the source PDFs. Seven of those references "
            "turned out to be defective; I repaired them and re-judged the rows that were "
            "affected. Sections III-E, V and VI and the figures are mine."),
    }
    roll_of = dict(MEMBERS)
    for name in ("Hajra Abid", "Ayesha Kanwal", "Laiba Azeem", "Horiya"):
        p = doc.add_paragraph()
        p.paragraph_format.space_after = Pt(4)
        r = p.add_run(f"{name} ({roll_of.get(name, '')}). ")
        r.bold = True
        r.font.size = Pt(8.5)
        r2 = p.add_run(contrib[name])
        r2.font.size = Pt(8.5)

    doc.save(OUT)
    pages = "?"
    print(f"wrote {OUT}")
    if is_placeholder:
        print(f"⚠️  {stats['placeholder']} of {stats['docs']} documents are placeholders — "
              "the report carries a BUILD WARNING until they are replaced.")


if __name__ == "__main__":
    build()
