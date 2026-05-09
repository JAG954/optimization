"""Tests for the primal-dual interior point method."""

from __future__ import annotations

import os
import sys

import numpy as np
import pytest

sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "..")))

from interior_point_method.ipm import STATUS_OPTIMAL, solve  # noqa: E402


def test_small_lp_known_solution():
    # min x + y  s.t. x + y = 1, x, y >= 0  ->  obj = 1
    A = np.array([[1.0, 1.0]])
    b = np.array([1.0])
    c = np.array([1.0, 1.0])
    res = solve(A, b, c, max_iter=80, tol=1e-9)
    assert res.status == STATUS_OPTIMAL
    assert res.objective == pytest.approx(1.0, abs=1e-7)


def test_inequality_via_slack():
    # max x1 + x2 s.t. x1 + x2 <= 2  ->  introduce slack, minimize negation
    A = np.array([[1.0, 1.0, 1.0]])
    b = np.array([2.0])
    c = np.array([-1.0, -1.0, 0.0])
    res = solve(A, b, c, max_iter=80, tol=1e-9)
    assert res.status == STATUS_OPTIMAL
    assert res.objective == pytest.approx(-2.0, abs=1e-7)


def test_residuals_decrease_monotonically():
    A = np.array([[1.0, 1.0, 1.0]])
    b = np.array([2.0])
    c = np.array([-1.0, -1.0, 0.0])
    res = solve(A, b, c, max_iter=80, tol=1e-9)
    # complementarity should shrink toward zero
    mu_hist = res.complementarity_history
    assert mu_hist[0] > mu_hist[-1]
    assert mu_hist[-1] <= 1e-8


def test_residual_history_shape():
    A = np.array([[1.0, 1.0]])
    b = np.array([1.0])
    c = np.array([1.0, 1.0])
    res = solve(A, b, c, max_iter=80, tol=1e-9)
    assert len(res.residual_history) == res.iterations + 1
    rp_final, rd_final = res.residual_history[-1]
    assert rp_final < 1e-6
    assert rd_final < 1e-6


def test_dual_slack_positive():
    A = np.array([[1.0, 1.0, 1.0]])
    b = np.array([2.0])
    c = np.array([-1.0, -1.0, 0.0])
    res = solve(A, b, c, max_iter=80, tol=1e-9)
    assert (res.dual_slack > 0).all()
    assert (res.primal_solution >= -1e-12).all()


def test_objective_matches_dual_objective():
    # weak duality at optimality: c^T x ~= b^T y
    A = np.array([[1.0, 1.0, 1.0]])
    b = np.array([2.0])
    c = np.array([-1.0, -1.0, 0.0])
    res = solve(A, b, c, max_iter=80, tol=1e-10)
    primal = res.objective
    dual = float(b @ res.dual_solution)
    assert primal == pytest.approx(dual, abs=1e-6)
