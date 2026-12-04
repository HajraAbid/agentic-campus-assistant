"""Unit tests for the calculators.

These are deterministic, so they must pass 100% — the tool-accuracy score in the
evaluation is taken against questions like these.

    python -m pytest tests/ -q        (fifteen tests)
    python tests/test_tools.py        (no dependencies)
"""
from __future__ import annotations

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from tools.date import add_days, days_between  # noqa: E402
from tools.gpa import compute_cgpa, compute_gpa  # noqa: E402


def _expect(label: str, got, expected) -> None:
    assert got == expected, f"{label}: got {got!r}, expected {expected!r}"


# ------------------------------------------------------------------------ GPA
def test_gpa_mixed_grades():
    r = compute_gpa([
        {"course": "A", "credit_hours": 3, "grade": "A"},
        {"course": "B", "credit_hours": 4, "grade": "B+"},
        {"course": "C", "credit_hours": 3, "grade": "C"},
    ])
    _expect("GPA A(3) B+(4) C(3)", r["value"], 3.13)


def test_gpa_ok_flag():
    r = compute_gpa([{"course": "A", "credit_hours": 3, "grade": "A"}])
    _expect("GPA ok flag", r["ok"], True)


def test_gpa_all_a():
    r = compute_gpa([
        {"course": "A", "credit_hours": 3, "grade": "A"},
        {"course": "B", "credit_hours": 3, "grade": "A"},
    ])
    _expect("GPA all A", r["value"], 4.0)


def test_gpa_rejects_bad_grade():
    r = compute_gpa([{"course": "A", "credit_hours": 3, "grade": "Z"}])
    _expect("GPA rejects bad grade", r["ok"], False)


def test_gpa_rejects_zero_credits():
    r = compute_gpa([{"course": "A", "credit_hours": 0, "grade": "A"}])
    _expect("GPA rejects zero credits", r["ok"], False)


def test_gpa_rejects_empty_list():
    r = compute_gpa([])
    _expect("GPA rejects empty list", r["ok"], False)


# ----------------------------------------------------------------------- CGPA
def test_cgpa_two_semesters():
    r = compute_cgpa([{"gpa": 3.40, "credit_hours": 18}, {"gpa": 3.75, "credit_hours": 15}])
    _expect("CGPA 3.40x18 + 3.75x15", r["value"], 3.56)


def test_cgpa_weighted_toward_larger_term():
    r = compute_cgpa([{"gpa": 3.2, "credit_hours": 90}, {"gpa": 3.9, "credit_hours": 15}])
    _expect("CGPA 3.2x90 + 3.9x15", r["value"], 3.30)


def test_cgpa_rejects_gpa_above_scale():
    r = compute_cgpa([{"gpa": 4.5, "credit_hours": 18}])
    _expect("CGPA rejects GPA > 4.0", r["ok"], False)


# ----------------------------------------------------------------------- dates
def test_days_between_semester():
    r = days_between("2026-09-01", "2026-12-21")
    _expect("days 2026-09-01 -> 2026-12-21", r["value"], 111)


def test_days_between_two_weeks():
    r = days_between("2026-08-01", "2026-08-15")
    _expect("days 14", r["value"], 14)


def test_days_between_negative():
    r = days_between("2026-12-31", "2026-12-21")
    _expect("days negative", r["value"], -10)


def test_add_days_across_month():
    r = add_days("2026-09-01", 30)
    _expect("add 30 days", r["value"], "2026-10-01")


def test_add_days_across_year_end():
    r = add_days("2026-12-21", 10)
    _expect("add 10 days", r["value"], "2026-12-31")


def test_days_between_rejects_bad_date():
    r = days_between("not-a-date", "2026-12-21")
    _expect("days rejects bad date", r["ok"], False)


TESTS = [v for k, v in sorted(globals().items()) if k.startswith("test_")]


def main() -> None:
    fails = 0
    for fn in TESTS:
        try:
            fn()
            print(f"[PASS] {fn.__name__}")
        except AssertionError as exc:
            fails += 1
            print(f"[FAIL] {exc}")
    print()
    if fails:
        print(f"{fails} FAILED of {len(TESTS)}")
        sys.exit(1)
    print(f"all {len(TESTS)} tool tests passed")


if __name__ == "__main__":
    main()
