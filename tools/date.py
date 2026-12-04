"""Date calculator.

TODO (Ayesha):
  [ ] Add working-day support (skip weekends + public holidays from the calendar
      documents) if the test questions need it.
  [ ] Unit tests in tests/test_tools.py.
"""
from __future__ import annotations

from datetime import date, datetime, timedelta


def _parse(value) -> date:
    if isinstance(value, date) and not isinstance(value, datetime):
        return value
    return datetime.strptime(str(value).strip(), "%Y-%m-%d").date()


def days_between(start, end) -> dict:
    """Signed day difference: end - start."""
    try:
        a, b = _parse(start), _parse(end)
    except Exception as exc:  # noqa: BLE001
        return {"ok": False, "value": None, "explain": f"bad date: {exc}"}

    delta = (b - a).days
    return {
        "ok": True,
        "value": delta,
        "explain": f"{a.isoformat()} to {b.isoformat()} is {abs(delta)} days"
                   + ("" if delta >= 0 else " (end is before start)"),
    }


def add_days(start, days) -> dict:
    """Add (or subtract) a number of days and return the resulting date."""
    try:
        a = _parse(start)
        n = int(days)
    except Exception as exc:  # noqa: BLE001
        return {"ok": False, "value": None, "explain": f"bad input: {exc}"}

    result = a + timedelta(days=n)
    return {
        "ok": True,
        "value": result.isoformat(),
        "explain": f"{a.isoformat()} + {n} days = {result.isoformat()}",
    }


def is_weekend(value) -> bool:
    """True for Saturday/Sunday."""
    try:
        return _parse(value).weekday() >= 5
    except Exception:  # noqa: BLE001
        return False
