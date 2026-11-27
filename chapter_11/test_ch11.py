import pytest

from run_eval import grade, wilson


def test_wilson_matches_the_chapter():
    lo, hi = wilson(38, 45)
    assert round(lo * 100) == 71 and round(hi * 100) == 92


def test_wilson_stays_inside_zero_and_one():
    lo, hi = wilson(0, 10)
    assert lo == pytest.approx(0.0, abs=1e-12) and 0 < hi < 1
    lo, hi = wilson(10, 10)
    assert 0 < lo < 1 and hi == pytest.approx(1.0)


def test_grade_rules():
    answerable = {"answerable": True, "source": "m1"}
    assert grade(answerable, {"declined": False, "sources": ["m1"], "correct": True})
    assert not grade(answerable, {"declined": False, "sources": ["m2"], "correct": True})
    assert not grade(answerable, {"declined": True, "sources": [], "correct": False})
    assert grade({"answerable": False, "source": None}, {"declined": True})
