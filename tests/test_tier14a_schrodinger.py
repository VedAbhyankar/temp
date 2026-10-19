"""Tier 14a's evolution: the Thomas solve, the Crank-Nicolson step's norm against an explicit
step's, and the norm kept to the counted budget (A14a.1, A14a.2)."""

import math
import random

import pytest

from engine.tier14a_waves_of_matter.constants import HBAR
from engine.tier14a_waves_of_matter.errors import norm_budget
from engine.tier14a_waves_of_matter.grid import Grid, hamiltonian
from engine.tier14a_waves_of_matter.observables import norm_squared, require_unit_norm
from engine.tier14a_waves_of_matter.schrodinger import (
    crank_nicolson_step,
    evolve,
    thomas_solve,
)

NM = 1e-9
MASS = 9.1093837015e-31


def _gaussian(grid, sigma):
    norm = (2.0 * math.pi * sigma * sigma) ** -0.25
    return [norm * math.exp(-(x * x) / (4.0 * sigma * sigma)) + 0j for x in grid.points()]


def _dense_solve(matrix, rhs):
    """Gaussian elimination with partial pivoting on a dense matrix: the reference answer."""
    n = len(rhs)
    rows = [list(matrix[i]) + [rhs[i]] for i in range(n)]
    for col in range(n):
        pivot = max(range(col, n), key=lambda r: abs(rows[r][col]))
        rows[col], rows[pivot] = rows[pivot], rows[col]
        for r in range(col + 1, n):
            factor = rows[r][col] / rows[col][col]
            for c in range(col, n + 1):
                rows[r][c] -= factor * rows[col][c]
    x = [0j] * n
    for i in range(n - 1, -1, -1):
        x[i] = (rows[i][n] - sum(rows[i][c] * x[c] for c in range(i + 1, n))) / rows[i][i]
    return x


def test_the_thomas_solve_matches_gaussian_elimination_on_a_random_system():
    # A14a.2: the tridiagonal solve, checked against dense elimination on a diagonally
    # dominant complex system of 12 rows.
    rng = random.Random(14)
    n = 12
    lower = [complex(rng.uniform(-1, 1), rng.uniform(-1, 1)) for _ in range(n)]
    upper = [complex(rng.uniform(-1, 1), rng.uniform(-1, 1)) for _ in range(n)]
    diag = [complex(4.0 + rng.random(), rng.uniform(-1, 1)) for _ in range(n)]
    rhs = [complex(rng.uniform(-1, 1), rng.uniform(-1, 1)) for _ in range(n)]
    dense = [[0j] * n for _ in range(n)]
    for i in range(n):
        dense[i][i] = diag[i]
        if i > 0:
            dense[i][i - 1] = lower[i]
        if i < n - 1:
            dense[i][i + 1] = upper[i]
    x = thomas_solve(lower, diag, upper, rhs)
    reference = _dense_solve(dense, rhs)
    assert max(abs(a - b) for a, b in zip(x, reference)) < 1e-13


def test_explicit_euler_breaks_the_budget_in_its_first_step():
    # A14a.2: the explicit step (1 - i dt H / hbar) psi grows the norm by (dt H / hbar)^2 per step,
    # far beyond the counted budget; Crank-Nicolson's step keeps it inside (the next test).
    grid = Grid(-15.0 * NM, 0.1 * NM, 301)
    potential = [0.0] * grid.n
    psi = _gaussian(grid, 1.0 * NM)
    dt = 2.0 * MASS * (1.0 * NM) ** 2 / HBAR.value / 500.0
    h_psi = hamiltonian(grid, psi, potential, MASS)
    euler = [p - 1j * dt / HBAR.value * h for p, h in zip(psi, h_psi)]
    drift = abs(norm_squared(grid, euler).value - 1.0)
    assert drift > 1e3 * norm_budget(grid.n)  # the explicit step is not unitary
    cn = crank_nicolson_step(grid, psi, potential, MASS, dt)
    assert abs(norm_squared(grid, cn).value - 1.0) <= norm_budget(grid.n)


def test_a_wave_function_of_norm_two_is_refused():
    # A14a.1: a particle's probability integrates to one; a wave of norm two is refused.
    grid = Grid(-15.0 * NM, 0.1 * NM, 301)
    psi = _gaussian(grid, 1.0 * NM)
    require_unit_norm(grid, psi)
    doubled = [math.sqrt(2.0) * p for p in psi]
    with pytest.raises(ValueError, match="A14a.1"):
        require_unit_norm(grid, doubled)


def test_the_norm_is_kept_to_the_counted_budget_over_two_thousand_steps():
    # A14a.1, A14a.2: a packet in a well's slope, 2000 steps; every step passes evolve's check, and
    # the norm after the last is within the budget summed over the steps.
    grid = Grid(-15.0 * NM, 0.15 * NM, 201)
    potential = [1e-22 * (grid.position(j) / NM) ** 2 for j in range(grid.n)]
    psi = _gaussian(grid, 1.0 * NM)
    dt = 2.0 * MASS * (1.0 * NM) ** 2 / HBAR.value / 400.0
    last = None
    for _, last in evolve(grid, psi, potential, MASS, dt, 2000):
        pass
    drift = abs(norm_squared(grid, last).value - 1.0)
    assert drift <= 2000 * norm_budget(grid.n)
