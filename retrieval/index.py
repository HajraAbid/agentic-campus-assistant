"""Search the persisted index.

Two backends, chosen automatically:

  faiss   cosine similarity over all-MiniLM-L6-v2 embeddings.
          This is the one the spec requires, and the one we submit with.

  bm25    pure-python keyword ranking over the same chunks. No dependencies.
          A development fallback so the other three can run the pipeline before
          PyTorch finishes installing, and so nobody is blocked if it fails.

To force a backend:  RETRIEVER=bm25  or  RETRIEVER=faiss
"""
from __future__ import annotations

import json
import logging
import math
import os
import re
import sys
from collections import Counter
from pathlib import Path

# Keep the terminal readable during the live demo. The model is loaded once and
# these only ever produced a progress bar and an unauthenticated-Hub notice,
# both of which read as errors on a projector.
os.environ.setdefault("HF_HUB_DISABLE_PROGRESS_BARS", "1")
os.environ.setdefault("TRANSFORMERS_VERBOSITY", "error")
logging.getLogger("huggingface_hub").setLevel(logging.ERROR)

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

import config

_chunks: list[dict] | None = None
_faiss_index = None
_model = None
_bm25 = None

_TOKEN = re.compile(r"[a-z0-9]+")

STOP = {
    "the", "a", "an", "is", "are", "was", "were", "of", "to", "in", "on", "for",
    "and", "or", "what", "how", "when", "which", "do", "does", "i", "my", "me",
    "if", "at", "by", "with", "can", "be", "it", "this", "that", "from", "as",
}


def tokenize(text: str) -> list[str]:
    return [t for t in _TOKEN.findall(text.lower()) if t not in STOP]


# --------------------------------------------------------------------------- bm25
class BM25:
    """Okapi BM25. Small corpus, so we just build it in memory on load."""

    def __init__(self, docs: list[list[str]], k1: float = 1.5, b: float = 0.75):
        self.k1, self.b = k1, b
        self.docs = docs
        self.n = len(docs)
        self.avgdl = sum(len(d) for d in docs) / max(1, self.n)
        self.tf = [Counter(d) for d in docs]
        df: Counter = Counter()
        for d in docs:
            df.update(set(d))
        self.idf = {
            t: math.log(1 + (self.n - f + 0.5) / (f + 0.5)) for t, f in df.items()
        }

    def scores(self, query: list[str]) -> list[float]:
        out = []
        for i, tf in enumerate(self.tf):
            dl = len(self.docs[i])
            s = 0.0
            for q in query:
                if q not in tf:
                    continue
                f = tf[q]
                denom = f + self.k1 * (1 - self.b + self.b * dl / self.avgdl)
                s += self.idf.get(q, 0.0) * (f * (self.k1 + 1)) / denom
            out.append(s)
        return out


# --------------------------------------------------------------------------- load
def _load_chunks() -> list[dict]:
    global _chunks
    if _chunks is not None:
        return _chunks

    path = config.INDEX_DIR / "chunks.json"
    if not path.exists():
        raise FileNotFoundError(
            f"No index at {path}. Run: python retrieval/build_index.py"
        )
    _chunks = json.loads(path.read_text(encoding="utf-8"))
    return _chunks


def _backend() -> str:
    forced = os.getenv("RETRIEVER", "").strip().lower()
    if forced in {"bm25", "faiss"}:
        return forced
    return "faiss" if (config.INDEX_DIR / "faiss.index").exists() else "bm25"


def _load_faiss():
    global _faiss_index, _model
    if _faiss_index is not None:
        return _faiss_index, _model

    import faiss
    from sentence_transformers import SentenceTransformer

    # transformers resets logging when it imports, so silencing the Hub has to
    # happen after it — otherwise an unauthenticated-request notice lands in the
    # middle of the live demo and reads as a failure.
    logging.getLogger("huggingface_hub").setLevel(logging.ERROR)
    logging.getLogger("transformers").setLevel(logging.ERROR)

    _faiss_index = faiss.read_index(str(config.INDEX_DIR / "faiss.index"))
    _model = SentenceTransformer(config.EMBED_MODEL)
    return _faiss_index, _model


def _load_bm25() -> BM25:
    global _bm25
    if _bm25 is None:
        chunks = _load_chunks()
        _bm25 = BM25([tokenize(c["text"]) for c in chunks])
    return _bm25


# --------------------------------------------------------------------------- search
def search(query: str, k: int = 5) -> list[dict]:
    """Return the top-k chunks for a query, best first."""
    chunks = _load_chunks()

    if _backend() == "faiss":
        import numpy as np

        index, model = _load_faiss()
        vec = np.asarray(
            model.encode([query], convert_to_numpy=True, normalize_embeddings=True),
            dtype="float32",
        )
        scores, ids = index.search(vec, k)
        pairs = [(float(s), int(i)) for s, i in zip(scores[0], ids[0]) if i >= 0]
    else:
        bm = _load_bm25()
        scored = [(s, i) for i, s in enumerate(bm.scores(tokenize(query))) if s > 0]
        scored.sort(reverse=True)
        pairs = scored[:k]

    out = []
    for score, idx in pairs:
        rec = dict(chunks[idx])
        rec["score"] = round(score, 4)
        out.append(rec)
    return out


def backend_name() -> str:
    return _backend()
