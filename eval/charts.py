"""Figures for the report.

Reads eval/results.csv and, when it exists, eval/judged.csv.

  fig1_v1_v2_v3.png   mean correctness per mode (needs the LLM judge)
  fig2_recall.png     recall@k by mode (needs no judge — always produced)
  fig3_routes.png     route distribution (needs no judge)

    python eval/charts.py
"""
from __future__ import annotations

import csv
import sys
from collections import Counter, defaultdict
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

HERE = Path(__file__).resolve().parent
RESULTS = HERE / "results.csv"
JUDGED = HERE / "judged.csv"
FIGS = HERE / "figs"

INK = "#1F2D3A"
CORE = "#3D6B7D"
MID = "#6E93A3"
PALE = "#B4C4CD"


def _split(v: str) -> list[str]:
    return [x for x in (v or "").split(";") if x]


def recall_at(rows: list[dict], k: int) -> float:
    """Gold ids name a document; retrieved ids are chunks of it.

    Comparing them exactly scores every question as a miss, which is what made
    this figure render as empty axes. Match on the document part.
    """
    hit = total = 0
    for r in rows:
        gold = _split(r.get("gold_chunk_ids", ""))
        if not gold:
            continue
        total += 1
        retrieved = _split(r.get("retrieved_ids", ""))[:k]
        if any(g.split("#")[0] in r_ for g in gold for r_ in retrieved):
            hit += 1
    return 100 * hit / total if total else 0.0


def style(ax, title, ylabel):
    ax.set_title(title, fontsize=11, color=INK, pad=10)
    ax.set_ylabel(ylabel, fontsize=9, color=INK)
    ax.spines[["top", "right"]].set_visible(False)
    ax.spines[["left", "bottom"]].set_color("#9AAAB4")
    ax.tick_params(colors=INK, labelsize=8.5)


def main() -> None:
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt

    if not RESULTS.exists():
        raise SystemExit(f"{RESULTS} not found. Run eval/run_eval.py first.")
    FIGS.mkdir(exist_ok=True)

    with RESULTS.open(encoding="utf-8") as fh:
        rows = [r for r in csv.DictReader(fh) if r.get("status") != "error"]

    by_mode: dict[str, list[dict]] = defaultdict(list)
    for r in rows:
        by_mode[r["mode"]].append(r)

    order = [m for m in ("v1_llm_only", "v2_rag_only", "v3_full") if m in by_mode]
    labels = {"v1_llm_only": "V1\nLLM only", "v2_rag_only": "V2\nRAG only",
              "v3_full": "V3\nfull agentic"}

    # ---- Fig 2: recall@k, no judge needed -------------------------------
    # k=1 and k=3 only: these are the two columns Table II reports, so the
    # legend cannot promise a series the table does not show.
    # V1 performs no retrieval at all, so it has no recall to plot — Table II
    # reports it as n/a rather than zero, and so does this figure.
    ks = [1, 3]
    retr_order = [m for m in order if m != "v1_llm_only"]
    fig, ax = plt.subplots(figsize=(5.2, 3.2))
    width = 0.34
    colours = [PALE, CORE]
    for i, k in enumerate(ks):
        vals = [recall_at(by_mode[m], k) for m in retr_order]
        xs = [j + (i - (len(ks) - 1) / 2) * width for j in range(len(retr_order))]
        bars = ax.bar(xs, vals, width, label=f"recall@{k}", color=colours[i])
        for b, v in zip(bars, vals):
            ax.text(b.get_x() + b.get_width() / 2, v + 1.5, f"{v:.0f}",
                    ha="center", fontsize=7.5, color=INK)
    ax.set_xticks(range(len(retr_order)))
    ax.set_xticklabels([labels[m].replace("\n", " ") for m in retr_order], fontsize=8.5)
    ax.set_ylim(0, 112)
    style(ax, "Retrieval recall@k by system", "recall (%)")
    ax.legend(frameon=False, fontsize=8, ncol=2)
    fig.tight_layout()
    fig.savefig(FIGS / "fig2_recall.png", dpi=300)
    print(f"wrote {FIGS / 'fig2_recall.png'}")

    # ---- Fig 3: route distribution --------------------------------------
    if "v3_full" in by_mode:
        counts = Counter((r.get("route") or "none") for r in by_mode["v3_full"])
        fig, ax = plt.subplots(figsize=(5.2, 3.0))
        keys = list(counts)
        ax.barh(keys, [counts[k] for k in keys], color=CORE, height=0.55)
        for i, k in enumerate(keys):
            ax.text(counts[k] + 0.2, i, str(counts[k]), va="center", fontsize=8, color=INK)
        ax.set_xlabel("questions", fontsize=9, color=INK)
        style(ax, "Router decisions across the 30-question test set", "")
        fig.tight_layout()
        fig.savefig(FIGS / "fig3_routes.png", dpi=300)
        print(f"wrote {FIGS / 'fig3_routes.png'}")

    # ---- Fig 1: correctness, needs the judge ----------------------------
    if not JUDGED.exists():
        print("skip fig1: eval/judged.csv not found (run eval/judge.py with an API key)")
        return

    with JUDGED.open(encoding="utf-8") as fh:
        jrows = [r for r in csv.DictReader(fh) if r.get("status") != "error"]

    by_mode_c: dict[str, list[float]] = defaultdict(list)
    for r in jrows:
        if r.get("correctness"):
            by_mode_c[r["mode"]].append(float(r["correctness"]))

    modes = [m for m in order if m in by_mode_c]
    if not modes:
        return
    means = [sum(by_mode_c[m]) / len(by_mode_c[m]) for m in modes]

    fig, ax = plt.subplots(figsize=(5.2, 3.2))
    bars = ax.bar([labels[m].replace("\n", " ") for m in modes], means,
                  color=[PALE, MID, CORE][:len(modes)])
    ax.set_ylim(0, 5)
    for b, v in zip(bars, means):
        ax.text(b.get_x() + b.get_width() / 2, v + 0.08, f"{v:.2f}",
                ha="center", fontsize=8.5, color=INK)
    style(ax, "Answer correctness (LLM judge, 1-5)", "mean score")
    fig.tight_layout()
    fig.savefig(FIGS / "fig1_v1_v2_v3.png", dpi=300)
    print(f"wrote {FIGS / 'fig1_v1_v2_v3.png'}")


if __name__ == "__main__":
    main()
