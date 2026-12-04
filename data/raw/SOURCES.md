# Corpus provenance

Every document in this folder is extracted from an official FAST-NUCES
publication. Nothing here is synthetic.

## Primary sources (downloaded)

| File | Source | Retrieved |
|---|---|---|
| `_source_pdfs/Academic_Rules_Handbook_2026.pdf` | `https://nu.edu.pk/public/downloads/Academic_Rules_Handbook_2026.pdf` | 3 Dec 2026 |
| `_source_pdfs/Student_Handbook_2026.pdf` | `https://nu.edu.pk/public/downloads/Student_Handbook_2026.pdf` | 3 Dec 2026 |
| `_source_pdfs/MS_HandBook_2026.pdf` | `https://nu.edu.pk/public/downloads/MS_HandBook_2026.pdf` | 3 Dec 2026 |
| `fees/fee_structure_2026.txt` | `https://nu.edu.pk/Admissions/FeeStructure` | 3 Dec 2026 |
| `calendar/academic_schedule_2026.txt` | `https://nu.edu.pk/Admissions/Schedule` | 3 Dec 2026 |

## How the corpus was built

```
python scripts/pdf_to_sections.py   # splits the three handbooks at chapter headings
python scripts/fetch_pages.py       # pulls the fee and schedule web pages
python retrieval/build_index.py     # chunk, embed, index
```

`pdf_to_sections.py` uses each handbook's own table of contents to find chapter
boundaries. Two handbooks have no machine-readable contents page, so those are
split into fixed six-page parts. Every file records its source PDF and starting
page in its first line.

## Categories

Documents are filed by the topic of their content, not by who collected them:

- `academic_policy/` — attendance, grading, assessment, registration, honesty, AI policy
- `fees/` — fee structure, refunds, financial rules
- `calendar/` — semester schedule, summer rules, medium of instruction
- `catalog/` — degree requirements, graduation awards
- `student_services/` — library and campus services

## Caveats for the report

- The handbooks are **institutional**, not Lahore-campus-specific. FAST-NUCES
  issues one handbook for all campuses; Lahore material appears as a section
  within it rather than as a separate document.
- Sections extracted by page range (rather than by chapter heading) carry an
  approximate title. This is stated in the report's limitations.
- The fee figures are those published for academic year 2026-27 and may change
  without notice; the handbook disclaims this explicitly.

## Rebuilding

```bash
python scripts/pdf_to_sections.py
python scripts/fetch_pages.py
python retrieval/build_index.py
python eval/run_eval.py --all
```
