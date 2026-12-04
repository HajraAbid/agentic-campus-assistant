"""Fig. 1 — system architecture, generated from the real pipeline.

Draws the graph that graph.py actually compiles: router branches to retrieval,
tool or out-of-scope; retrieval and tool converge on the answer agent; the
verifier loops back with a bounded retry.

    python report/figures/architecture.py
"""
from __future__ import annotations

import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent.parent))

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import FancyArrowPatch, FancyBboxPatch

INK = "#1F2D3A"
CORE = "#3D6B7D"      # the four agents
SIDE = "#7A8C99"      # supporting components
TERM = "#B4C4CD"      # terminals
LIGHT = "#EAF0F3"
RED = "#8A4B54"

fig, ax = plt.subplots(figsize=(10.0, 5.2))
ax.set_xlim(0, 1)
ax.set_ylim(0, 1)
ax.axis("off")


def box(x, y, w, h, title, sub=None, fc=LIGHT, ec=CORE, tc=INK, fs=10.0):
    ax.add_patch(FancyBboxPatch(
        (x, y), w, h,
        boxstyle="round,pad=0.010,rounding_size=0.018",
        linewidth=1.3, edgecolor=ec, facecolor=fc, zorder=3,
    ))
    if sub:
        ax.text(x + w / 2, y + h * 0.68, title, ha="center", va="center",
                fontsize=fs, color=tc, fontweight="bold", zorder=4)
        ax.text(x + w / 2, y + h * 0.27, sub, ha="center", va="center",
                fontsize=fs - 2.2, color=tc, linespacing=1.4, zorder=4)
    else:
        ax.text(x + w / 2, y + h / 2, title, ha="center", va="center",
                fontsize=fs, color=tc, fontweight="bold", zorder=4)


def arrow(p0, p1, rad=0.0, color=INK, lw=1.3, style="-|>", ls="-", shrink=3):
    ax.add_patch(FancyArrowPatch(
        p0, p1, connectionstyle=f"arc3,rad={rad}",
        arrowstyle=style, mutation_scale=11, linewidth=lw,
        color=color, zorder=2, linestyle=ls,
        shrinkA=shrink, shrinkB=shrink,
    ))


# ------------------------------------------------------------------ nodes
box(0.015, 0.435, 0.135, 0.135, "Student\nquery", fc=TERM, ec=SIDE, fs=10)
box(0.200, 0.420, 0.150, 0.165, "Router Agent", "docs · tool · both\nout-of-scope",
    fc=CORE, tc="white")
box(0.400, 0.715, 0.165, 0.150, "Retrieval Agent", "rewrite query\ntop-5 chunks",
    fc=CORE, tc="white")
box(0.400, 0.925, 0.165, 0.068, "Vector store", "FAISS · all-MiniLM-L6-v2", fs=8.4)
box(0.400, 0.250, 0.165, 0.145, "Tool Agent", "GPA / CGPA\ndate calc",
    fc=CORE, tc="white")
box(0.400, 0.040, 0.165, 0.130, "Out of scope", "polite refusal", fs=9.2)
box(0.615, 0.420, 0.150, 0.165, "Answer Agent", "grounded answer\nwith citations",
    fc=CORE, tc="white")
box(0.805, 0.420, 0.140, 0.165, "Verifier", "claim-by-claim\ngrounding check",
    fc=CORE, tc="white")
box(0.805, 0.235, 0.140, 0.105, "Final answer", fc=TERM, ec=SIDE, fs=10)

# ------------------------------------------------------------------ edges
arrow((0.150, 0.5025), (0.200, 0.5025))

arrow((0.350, 0.555), (0.400, 0.760), rad=-0.18)     # router -> retrieval
arrow((0.350, 0.470), (0.400, 0.330), rad=0.18)      # router -> tool
arrow((0.350, 0.440), (0.400, 0.108), rad=0.30, lw=1.1, color=SIDE)  # router -> oos

arrow((0.4825, 0.867), (0.4825, 0.923), style="<|-|>", lw=1.1, color=SIDE, shrink=2)

arrow((0.565, 0.755), (0.615, 0.575), rad=-0.16)     # retrieval -> answer
arrow((0.565, 0.320), (0.615, 0.440), rad=-0.16)     # tool -> answer

arrow((0.765, 0.5025), (0.805, 0.5025))              # answer -> verifier
arrow((0.875, 0.420), (0.875, 0.342))                # verifier -> final

ax.text(0.588, 0.107, "refused", ha="left", va="center", fontsize=8.0,
        color=SIDE, style="italic")
ax.text(0.885, 0.382, "grounded", ha="left", va="center", fontsize=8.0, color=INK)

# retry loop: verifier back to answer
arrow((0.855, 0.587), (0.703, 0.587), rad=0.62, color=RED, lw=1.2, ls=(0, (4, 2)))
ax.text(0.779, 0.760, "not grounded — retry (max 2)", ha="center", va="center",
        fontsize=8.0, color=RED, style="italic",
        bbox=dict(boxstyle="round,pad=0.22", fc="white", ec="none", alpha=0.95))

out = HERE / "architecture.png"
fig.savefig(out, dpi=300, bbox_inches="tight", facecolor="white", pad_inches=0.05)
print(f"wrote {out}")
