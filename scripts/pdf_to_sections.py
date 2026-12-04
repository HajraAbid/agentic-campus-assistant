"""Split the official FAST-NUCES PDFs into section-level documents.

The lecturer asks for at least thirty university documents. A handbook is not
one document — it is a book with numbered sections, and retrieving a whole
book chunk is useless. This splits each PDF at its top-level numbered headings
so every section becomes its own indexed document, with the source file and
page range recorded as provenance.

    python scripts/pdf_to_sections.py            # write sections
    python scripts/pdf_to_sections.py --dry-run  # just report what it finds

Source PDFs live in data/raw/_source_pdfs/ and are not modified.
"""
from __future__ import annotations

import argparse
import re
import sys
import unicodedata
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

import config  # noqa: E402

SOURCE_DIR = config.DATA_RAW / "_source_pdfs"

# running header repeated on nearly every page
NOISE = re.compile(
    r"^(national university of computer|undergraduate academic rules|"
    r"student handbook|ms handbook|fast-nuces|page\s*\d+|\d+\s*\|)"
    r".*$",
    re.IGNORECASE,
)

# "1. Medium of Instruction", "10. Policy on Generative AI Based Tools"
TOP_HEADING = re.compile(r"^\s*(\d{1,2})\.\s+([A-Z][A-Za-z0-9 ,&/'()\-]{3,72})\s*$")

# table-of-contents line: "1.  Medium of Instruction      1"
# spacing before the page number is inconsistent, so allow a single space
TOC_ENTRY = re.compile(r"^\s*(\d{1,2})\.\s+([^\n]{3,80}?)\s+(\d{1,3})\s*$", re.MULTILINE)

# a body line that might open a numbered section
BODY_NUM = re.compile(r"^\s*(\d{1,2})\.\s+(.+?)\s*$")

# route a section to a category by what its title is about
CATEGORY_RULES = [
    ("fees",              ("fee", "financial", "scholarship", "refund", "dues", "payment")),
    ("calendar",          ("academic year", "schedul", "calendar", "holiday", "semester")),
    ("catalog",           ("program", "curricul", "course", "degree requirement", "credit hour")),
    ("student_services",  ("library", "hostel", "conduct", "discipline", "sport", "transport",
                           "medical", "counselling", "student service")),
    ("academic_policy",   ("attendance", "grading", "gpa", "examination", "exam", "assessment",
                           "probation", "registration", "admission", "honesty", "plagiarism",
                           "retake", "graduation", "artificial intelligence", "generative",
                           "withdraw", "medium of instruction", "transfer")),
]


def slug(text: str) -> str:
    text = unicodedata.normalize("NFKD", text).encode("ascii", "ignore").decode()
    text = re.sub(r"[^a-zA-Z0-9]+", "_", text).strip("_").lower()
    return text[:60] or "section"


def categorise(title: str, body: str = "") -> str:
    """Pick a category from the title first, then the body.

    Page-range sections often get a vague auto-title, so the body is scored too;
    a title hit counts five times a body hit.
    """
    head = title.lower()
    text = body.lower()

    best, best_score = "academic_policy", 0
    for cat, keys in CATEGORY_RULES:
        score = sum(5 for k in keys if k in head)
        score += sum(min(text.count(k), 6) for k in keys)
        if score > best_score:
            best, best_score = cat, score
    return best


def clean_lines(text: str) -> list[str]:
    out = []
    for line in text.splitlines():
        s = line.strip()
        if not s:
            out.append("")
            continue
        if NOISE.match(s):
            continue
        if re.fullmatch(r"[ivxlc]{1,5}|\d{1,3}", s):  # roman / arabic page numbers
            continue
        out.append(s)
    return out


def parse_toc(page_texts: list[str]) -> dict[int, str]:
    """Read the table of contents so section boundaries can be matched exactly.

    Without this the splitter mistakes numbered paragraphs in the body for
    headings, and whole chapters get merged.
    """
    toc: dict[int, str] = {}
    for ptext in page_texts[:10]:
        for line in ptext.splitlines():
            m = TOC_ENTRY.match(line)
            if m:
                num = int(m.group(1))
                title = re.sub(r"\s+", " ", m.group(2)).strip()
                if num not in toc and 3 < len(title) < 80:
                    toc[num] = title
    return toc


def _norm(s: str) -> str:
    return re.sub(r"[^a-z0-9 ]+", "", s.lower()).strip()


def _matches_toc(candidate: str, expected: str) -> bool:
    a, b = _norm(candidate), _norm(expected)
    if not a or not b:
        return False
    n = min(len(a), len(b), 26)
    return a[:n] == b[:n]


PAGES_PER_DOC = 6


def _guess_title(chunk: str) -> str | None:
    """First short capitalised line in a page range — a decent section label."""
    for line in chunk.splitlines():
        s = line.strip()
        if not s or NOISE.match(s) or len(s) < 8 or len(s) > 70:
            continue
        if s.endswith((".", ",", ";", ":")):
            continue
        letters = [c for c in s if c.isalpha()]
        if len(letters) < 6:
            continue
        caps = sum(c.isupper() for c in letters) / len(letters)
        if caps > 0.5 or s.istitle():
            return s
    return None


def _page_range_split(path: Path, pages: list[str]) -> list[dict]:
    """Fallback for PDFs with no machine-readable contents page."""
    out = []
    for i in range(0, len(pages), PAGES_PER_DOC):
        block = pages[i:i + PAGES_PER_DOC]
        chunk = "\n".join(block)
        body = "\n".join(l for l in chunk.splitlines() if not NOISE.match(l.strip()))
        body = re.sub(r"[ \t]+", " ", body)
        body = re.sub(r"\n{3,}", "\n\n", body).strip()
        if len(body.split()) < 80:
            continue
        first, last = i + 1, min(i + PAGES_PER_DOC, len(pages))
        guessed = _guess_title(body)
        clean = re.sub(r"^[\d\s.\-•]+", "", guessed).strip() if guessed else ""
        if len(clean) < 10 or any(ch in clean for ch in "<>_•|"):
            clean = f"Part {i // PAGES_PER_DOC + 1} (pp. {first}-{last})"
        out.append({
            "title": clean,
            "num": i // PAGES_PER_DOC + 1,
            "start_page": first,
            "body": body,
            "words": len(body.split()),
            "source": path.name,
        })
    return out


def _heading_pattern(title: str) -> re.Pattern:
    """Match a heading as text, tolerating the line breaks pypdf inserts."""
    return re.compile(r"\s+".join(re.escape(w) for w in title.split()), re.IGNORECASE)


def split_pdf(path: Path) -> list[dict]:
    """Slice a PDF at its top-level chapter headings.

    Headings are located by their text from the table of contents, searched
    after the table of contents itself. Matching by line number alone was
    unreliable: the body numbers its paragraphs too, and headings wrap across
    lines when extracted.
    """
    from pypdf import PdfReader

    reader = PdfReader(str(path))
    pages = [p.extract_text() or "" for p in reader.pages]
    full = "\n\f\n".join(pages)          # \f marks a page boundary

    toc_matches = list(TOC_ENTRY.finditer(full))
    if not toc_matches:
        toc_matches = []

    toc: dict[int, str] = {}
    for m in toc_matches:
        num = int(m.group(1))
        title = re.sub(r"\s+", " ", m.group(2)).strip()
        if num not in toc and 3 < len(title) < 80:
            toc[num] = title

    toc_end = max((m.end() for m in toc_matches), default=0)

    # Search forward only. A title that also appears in a cross-reference is
    # otherwise matched before its own chapter, which scrambles the section
    # boundaries and files each chapter's text under the previous heading.
    located: list[tuple[int, int, str]] = []
    cursor = toc_end
    for num, title in sorted(toc.items()):
        m = _heading_pattern(title).search(full, cursor)
        if m:
            located.append((m.start(), num, title))
            cursor = m.start() + 1

    if len(located) < 2:
        print(f"  ({path.name}: no usable table of contents — using page ranges)")
        return _page_range_split(path, pages)

    located.sort()
    out = []
    for i, (pos, num, title) in enumerate(located):
        end = located[i + 1][0] if i + 1 < len(located) else len(full)
        body = full[pos:end]
        body = re.sub(r"[ \t]+", " ", body)
        body = re.sub(r"\n{3,}", "\n\n", body).strip()
        body = "\n".join(l for l in body.splitlines() if not NOISE.match(l.strip()))
        words = len(body.split())
        if words < 80:
            continue
        out.append({
            "title": title, "num": num,
            "start_page": full[:pos].count("\f") + 1,
            "body": body, "words": words, "source": path.name,
        })
    return out


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--dry-run", action="store_true")
    args = ap.parse_args()

    pdfs = sorted(SOURCE_DIR.glob("*.pdf"))
    if not pdfs:
        raise SystemExit(f"No source PDFs in {SOURCE_DIR}")

    total = 0
    for pdf in pdfs:
        sections = split_pdf(pdf)
        print(f"\n=== {pdf.name}: {len(sections)} sections ===")
        for s in sections:
            cat = categorise(s["title"], s["body"])
            print(f"  [{cat:17}] p{s['start_page']:>3}  {s['words']:>5}w  {s['num']:>2}. {s['title']}")
            if args.dry_run:
                continue
            folder = config.DATA_RAW / cat
            folder.mkdir(parents=True, exist_ok=True)
            name = f"{slug(s['title'])}.txt"
            (folder / name).write_text(
                f"# SOURCE: {s['source']} — section {s['num']}. {s['title']} "
                f"(from page {s['start_page']})\n\n{s['body']}\n",
                encoding="utf-8",
            )
        total += len(sections)

    print(f"\n{total} sections across {len(pdfs)} official documents")
    if args.dry_run:
        print("(dry run — nothing written)")


if __name__ == "__main__":
    main()
