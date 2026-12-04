"""Build the index from data/raw/.

Always writes data/index/chunks.json. Additionally writes a FAISS vector index
when sentence-transformers and faiss are installed — that is the version we
submit with. Without them it still writes the chunk store, and search falls back
to BM25 so the rest of the team can keep working.

Usage:
    python retrieval/build_index.py
"""
from __future__ import annotations

import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

import config


def chunk_text(text: str, chunk_tokens: int, overlap: int) -> list[str]:
    """Split text into overlapping word-based chunks.

    Words are a rough proxy for tokens. Dependency-free on purpose — the exact
    number is reported in the paper, not asserted as a token count.
    """
    words = text.split()
    if not words:
        return []

    step = max(1, chunk_tokens - overlap)
    chunks, start = [], 0
    while start < len(words):
        chunks.append(" ".join(words[start:start + chunk_tokens]))
        start += step
    return chunks


PLACEHOLDER_BANNER = "# PLACEHOLDER DOCUMENT"


def strip_banner(text: str) -> str:
    """Drop the placeholder banner so it is not indexed or quoted in answers.

    The banner stays on disk for whoever opens the file; it just must not
    become retrievable content.
    """
    lines = text.splitlines()
    while lines and (lines[0].startswith(PLACEHOLDER_BANNER) or not lines[0].strip()):
        lines.pop(0)
    return "\n".join(lines).strip()


def load_documents() -> list[dict]:
    """Every .txt/.md under data/raw/, excluding the sources manifest."""
    docs = []
    for path in sorted(config.DATA_RAW.rglob("*")):
        if path.suffix.lower() not in {".txt", ".md"}:
            continue
        if path.name == "SOURCES.md":
            continue
        text = strip_banner(path.read_text(encoding="utf-8", errors="ignore"))
        if text:
            # Two handbooks can contain a section of the same name, so the
            # source is qualified by its category folder — otherwise two
            # documents collide on one identifier and retrieval returns twins.
            doc_id = f"{path.parent.name}/{path.stem}"
            docs.append({"text": text, "source": doc_id, "page": None})
    return docs


def build_vectors(records: list[dict]) -> bool:
    """Try to build the FAISS index. Returns False if the deps are missing."""
    try:
        import faiss
        import numpy as np
        from sentence_transformers import SentenceTransformer
    except ImportError as exc:
        print(f"  [skip] embeddings unavailable ({exc}). Building BM25-only index.")
        return False

    print(f"  embedding {len(records)} chunks with {config.EMBED_MODEL}...")
    model = SentenceTransformer(config.EMBED_MODEL)
    vectors = model.encode(
        [r["text"] for r in records],
        show_progress_bar=True,
        convert_to_numpy=True,
        normalize_embeddings=True,
    )

    index = faiss.IndexFlatIP(vectors.shape[1])  # cosine, vectors are normalised
    index.add(np.asarray(vectors, dtype="float32"))
    faiss.write_index(index, str(config.INDEX_DIR / "faiss.index"))
    return True


def main() -> None:
    docs = load_documents()
    if not docs:
        raise SystemExit(f"No .txt/.md files under {config.DATA_RAW}. Collect documents first.")

    records: list[dict] = []
    for doc in docs:
        for i, chunk in enumerate(chunk_text(doc["text"], config.CHUNK_TOKENS, config.CHUNK_OVERLAP)):
            records.append({
                "text": chunk,
                "source": doc["source"],
                "page": doc["page"],
                "chunk_id": f"{doc['source']}#{i}",
            })

    print(f"{len(docs)} documents -> {len(records)} chunks")

    config.INDEX_DIR.mkdir(parents=True, exist_ok=True)
    (config.INDEX_DIR / "chunks.json").write_text(
        json.dumps(records, ensure_ascii=False, indent=1), encoding="utf-8"
    )

    has_vectors = build_vectors(records)

    mode = "FAISS + MiniLM" if has_vectors else "BM25 only (development)"
    print(f"\nIndex built: {mode}")
    print(f"  {config.INDEX_DIR}")
    if not has_vectors:
        print("  ⚠️  The submission requires the embedding pipeline. Install "
              "sentence-transformers and faiss-cpu, then re-run this script.")


if __name__ == "__main__":
    main()
