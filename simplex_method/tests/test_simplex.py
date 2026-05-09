"""Tests for the two-phase simplex implementation."""

from __future__ import annotations

import os
import sys

import numpy as np
import pytest

sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "..")))

from simplex_method.simplex import (  # noqa: E402
    STATUS_INFEASIBLE,
    STATUS_OPTIMAL,
    STATUS_UNBOUNDED,
    detect_redundant_rows,
    solve,
    solve_inequality,
)


def test_small_feasible_lp():
    # max 3x + 2y  s.t.  x + y <= 4,  x + 3y <= 6,  x,y >= 0
    res = solve_inequality(
        A_ub=np.array([[1.0, 1.0], [1.0, 3.0]]),
        b_ub=np.array([4.0, 6.0]),
        c=np.array([3.0, 2.0]),
        sense="max",
    )
    assert res.status == STATUS_OPTIMAL
    assert res.objective == pytest.approx(12.0, abs=1e-7)
    assert res.x[:2] == pytest.approx(np.array([4.0, 0.0]), abs=1e-7)


def test_minimization_sense():
    # min x + y  s.t.  x + y = 1, x, y >= 0   -> obj = 1
    A = np.array([[1.0, 1.0]])
    b = np.array([1.0])
    c = np.array([1.0, 1.0])
    res = solve(A, b, c, sense="min")
    assert res.status == STATUS_OPTIMAL
    assert res.objective == pytest.approx(1.0, abs=1e-7)


def test_infeasible_lp():
    # x + y <= 1, x + y >= 3, x, y >= 0 -> infeasible
    res = solve_inequality(
        A_ub=np.array([[1.0, 1.0]]),
        b_ub=np.array([1.0]),
        A_lb=np.array([[1.0, 1.0]]),
        b_lb=np.array([3.0]),
        c=np.array([1.0, 1.0]),
        sense="max",
    )
    assert res.status == STATUS_INFEASIBLE


def test_unbounded_lp():
    # max x  s.t.  -x <= 0  ->  x can grow without bound
    A_eq = np.zeros((0, 1))
    b_eq = np.zeros(0)
    c = np.array([1.0])
    res = solve(A_eq, b_eq, c, sense="max")
    assert res.status == STATUS_UNBOUNDED


def test_redundant_constraint_dropped():
    # The third equality is exactly the first, so it must be flagged.
    A = np.array([
        [1.0, 1.0, 1.0, 0.0],
        [2.0, 2.0, 0.0, 1.0],
        [1.0, 1.0, 1.0, 0.0],
    ])
    b = np.array([5.0, 10.0, 5.0])
    c = np.array([1.0, 2.0, 0.0, 0.0])
    res = solve(A, b, c, sense="max")
    assert res.status == STATUS_OPTIMAL
    assert 2 in res.redundant_rows_removed
    assert res.objective == pytest.approx(10.0, abs=1e-7)


def test_detect_redundant_rows_inconsistent():
    # First two rows agree on the same span; b conflicts on third row.
    A = np.array([
        [1.0, 1.0],
        [2.0, 2.0],
        [3.0, 3.0],
    ])
    b = np.array([1.0, 2.0, 4.0])  # 3.0 would be consistent; 4.0 is not
    with pytest.raises(ValueError):
        detect_redundant_rows(A, b)


def test_known_objective_consistency():
    # Diet-style LP solved by hand: min 2x + 3y s.t. x + y = 1, x, y >= 0  ->  x=1, y=0, obj=2
    A = np.array([[1.0, 1.0]])
    b = np.array([1.0])
    c = np.array([2.0, 3.0])
    res = solve(A, b, c, sense="min")
    assert res.status == STATUS_OPTIMAL
    assert res.objective == pytest.approx(2.0, abs=1e-7)


def test_phase_counts_recorded():
    res = solve_inequality(
        A_ub=np.array([[1.0, 1.0]]),
        b_ub=np.array([2.0]),
        c=np.array([1.0, 1.0]),
        sense="max",
    )
    assert res.status == STATUS_OPTIMAL
    assert res.phase1_iterations >= 0
    assert res.phase2_iterations >= 0
    assert res.iterations == res.phase1_iterations + res.phase2_iterations
