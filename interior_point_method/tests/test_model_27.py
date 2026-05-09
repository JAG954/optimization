"""Canonical regression tests for Model 27(a) and Model 27(b).

The model fits a non-negative, monotonically decreasing 3-tap filter
``b0 P_t + b1 P_{t-1} + b2 P_{t-2}`` to a 12-period observation
series. The optimal coefficients
are b0 = b1 = b2 = 1/3 for both objectives; the L1 objective value is
55/3, and the L-infinity objective value is 109/30.
"""

from __future__ import annotations

import os
import sys

import numpy as np
import pytest

sys.path.insert(
    0, os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))
)

from interior_point_method.ipm import STATUS_OPTIMAL, solve  # noqa: E402
from lp_model_library.data.model_inputs.model_27 import MODEL_27_SERIES  # noqa: E402


def _load_model_27_arrays():
    P = np.array([row["p"] for row in MODEL_27_SERIES], dtype=float)
    R = np.array([row["R"] for row in MODEL_27_SERIES], dtype=float)
    return P, R


def _build_l1(P, R, lags=2):
    T = R.size
    m_obs = T - lags
    X = np.column_stack([P[lags:], P[lags - 1:-1], P[lags - 2:-2]])
    y = R[lags:]
    n = 3 + 2 * m_obs + 2
    A = np.zeros((m_obs + 3, n))
    b = np.zeros(m_obs + 3)
    A[:m_obs, :3] = X
    for j in range(m_obs):
        A[j, 3 + j] = 1.0
        A[j, 3 + m_obs + j] = -1.0
        b[j] = y[j]
    A[m_obs, :3] = 1.0
    b[m_obs] = 1.0
    A[m_obs + 1, 0] = 1.0
    A[m_obs + 1, 1] = -1.0
    A[m_obs + 1, -2] = -1.0
    A[m_obs + 2, 1] = 1.0
    A[m_obs + 2, 2] = -1.0
    A[m_obs + 2, -1] = -1.0
    c = np.zeros(n)
    c[3:3 + 2 * m_obs] = 1.0
    return A, b, c, m_obs


def _build_linf(P, R, lags=2):
    T = R.size
    m_obs = T - lags
    X = np.column_stack([P[lags:], P[lags - 1:-1], P[lags - 2:-2]])
    y = R[lags:]
    n = 3 + 3 * m_obs + 2 + 1  # b, u, v, w, slk01, slk12, t
    A = np.zeros((m_obs + 3 + m_obs, n))
    b = np.zeros(m_obs + 3 + m_obs)
    u0 = 3
    v0 = u0 + m_obs
    w0 = v0 + m_obs
    s01 = w0 + m_obs
    s12 = s01 + 1
    t_idx = s12 + 1
    A[:m_obs, :3] = X
    for j in range(m_obs):
        A[j, u0 + j] = 1.0
        A[j, v0 + j] = -1.0
        b[j] = y[j]
    A[m_obs, :3] = 1.0
    b[m_obs] = 1.0
    A[m_obs + 1, 0] = 1.0
    A[m_obs + 1, 1] = -1.0
    A[m_obs + 1, s01] = -1.0
    A[m_obs + 2, 1] = 1.0
    A[m_obs + 2, 2] = -1.0
    A[m_obs + 2, s12] = -1.0
    for j in range(m_obs):
        r = m_obs + 3 + j
        A[r, u0 + j] = 1.0
        A[r, v0 + j] = 1.0
        A[r, w0 + j] = 1.0
        A[r, t_idx] = -1.0
    c = np.zeros(n)
    c[t_idx] = 1.0
    return A, b, c, m_obs, t_idx


def test_model_27_l1_solution():
    P, R = _load_model_27_arrays()
    A, b, c, _ = _build_l1(P, R)
    res = solve(A, b, c, max_iter=100, tol=1e-10)
    assert res.status == STATUS_OPTIMAL
    assert res.objective == pytest.approx(55.0 / 3.0, abs=1e-6)
    coeffs = res.primal_solution[:3]
    assert coeffs == pytest.approx(np.full(3, 1.0 / 3.0), abs=1e-5)


def test_model_27_linf_solution():
    P, R = _load_model_27_arrays()
    A, b, c, _, t_idx = _build_linf(P, R)
    res = solve(A, b, c, max_iter=100, tol=1e-10)
    assert res.status == STATUS_OPTIMAL
    assert res.objective == pytest.approx(109.0 / 30.0, abs=1e-6)
    assert res.primal_solution[t_idx] == pytest.approx(109.0 / 30.0, abs=1e-6)
    coeffs = res.primal_solution[:3]
    assert coeffs == pytest.approx(np.full(3, 1.0 / 3.0), abs=1e-5)


def test_model_27_canonical_values():
    P, R = _load_model_27_arrays()
    assert P.size == 12
    assert R.size == 12
    assert P[0] == pytest.approx(3.8)
    assert R[-1] == pytest.approx(2.7)
