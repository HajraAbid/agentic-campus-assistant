"""GPA / CGPA calculator.

Works as a plain function and as a LangGraph tool. Must never raise — return
{"ok": False, "value": None, "explain": "..."} on bad input instead.

TODO (Ayesha):
  [ ] Confirm the grade->point scale against the official university policy PDF
      in data/raw/ and fix GRADE_POINTS below if it differs.
  [ ] Handle repeated / replacement courses (best attempt counts).
  [ ] Write the unit tests in tests/test_tools.py.
"""
from __future__ import annotations

# Standard 4.0 scale — VERIFY against the university's own grading policy.
GRADE_POINTS = {
    "A+": 4.00, "A": 4.00, "A-": 3.67,
    "B+": 3.33, "B": 3.00, "B-": 2.67,
    "C+": 2.33, "C": 2.00, "C-": 1.67,
    "D+": 1.33, "D": 1.00, "F": 0.00,
}


def compute_gpa(courses: list[dict]) -> dict:
    """Weighted GPA for one semester.

    courses: [{"course": "CS101", "credit_hours": 3, "grade": "A"}, ...]
    """
    if not courses:
        return {"ok": False, "value": None, "explain": "no courses given"}

    total_points = 0.0
    total_credits = 0.0
    for c in courses:
        grade = str(c.get("grade", "")).strip().upper()
        credits = c.get("credit_hours")

        if grade not in GRADE_POINTS:
            return {"ok": False, "value": None, "explain": f"unknown grade '{grade}'"}
        if not isinstance(credits, (int, float)) or credits <= 0:
            return {"ok": False, "value": None, "explain": f"bad credit_hours {credits!r}"}

        total_points += GRADE_POINTS[grade] * credits
        total_credits += credits

    gpa = round(total_points / total_credits, 2)
    return {
        "ok": True,
        "value": gpa,
        "explain": f"{total_points:.2f} grade points / {total_credits:g} credit hours = GPA {gpa:.2f}",
    }


def compute_cgpa(semesters: list[dict]) -> dict:
    """Credit-weighted CGPA across semesters.

    semesters: [{"gpa": 3.40, "credit_hours": 18}, ...]
    """
    if not semesters:
        return {"ok": False, "value": None, "explain": "no semesters given"}

    total_points = 0.0
    total_credits = 0.0
    for s in semesters:
        gpa, credits = s.get("gpa"), s.get("credit_hours")
        if not isinstance(gpa, (int, float)) or not 0 <= gpa <= 4.0:
            return {"ok": False, "value": None, "explain": f"bad gpa {gpa!r}"}
        if not isinstance(credits, (int, float)) or credits <= 0:
            return {"ok": False, "value": None, "explain": f"bad credit_hours {credits!r}"}
        total_points += gpa * credits
        total_credits += credits

    cgpa = round(total_points / total_credits, 2)
    return {
        "ok": True,
        "value": cgpa,
        "explain": f"credit-weighted over {total_credits:g} hours = CGPA {cgpa:.2f}",
    }
