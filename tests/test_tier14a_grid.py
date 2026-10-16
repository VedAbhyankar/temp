"""Tier 14a's grid: the Laplacian with walls, the Hamiltonian as bands and as a function, and the
exact constants (A14a.3, A14a.4)."""

import math

import pytest

from engine.tier14a_waves_of_matter.constants import HBAR, PLANCK
from engine.tier14a_waves_of_matter.grid import Grid, hamiltonian, hamiltonian_bands, laplacian

NM = 1e-9


def test_a_sine_on_the_grid_is_an_eigenvector_of_the_laplacian_to_second_order():
    # sin(k pi x / L) between walls at 0 and L: the grid's second difference returns -(k pi / L)^2
    # times the sine, with the error (k pi dx / L)^2 / 12 relative (A14a.3).
    length, k = 1.0 * NM, 1
    previous = None
    for points in (99, 199):
        dx = length / (points + 1)
        grid = Grid(dx, dx, points)
        psi = [math.sin(k * math.pi * (j + 1) / (points + 1)) for j in range(points)]
        d2 = laplacian(grid, psi)
        eigenvalue = -(k * math.pi / length) ** 2
        worst = max(abs(d2[j] / psi[j] - eigenvalue) / abs(eigenvalue) for j in range(10, 80))
        assert worst <= (k * math.pi * dx / length) ** 2 / 6.0 + 1e-12
        if previous is not None:
            assert previous / worst == pytest.approx(4.0, rel=0.05)  # second order: x4 per halving
        previous = worst


def test_planck_constant_and_hbar_carry_no_range():
    # A14a.4: the SI of 2019 fixes h exactly, so its range is the binary64 gap alone.
    assert PLANCK.value == 6.62607015e-34
    assert HBAR.value == pytest.approx(1.054571817646156e-34, rel=1e-15)
    assert HBAR.radius < 1e-49


def test_the_hamiltonian_bands_give_the_same_operator_as_the_hamiltonian_function():
    grid = Grid(-1.0 * NM, 0.1 * NM, 21)
    potential = [1e-20 * j for j in range(grid.n)]
    mass = 9.1093837015e-31
    psi = [complex(math.cos(j), math.sin(0.5 * j)) for j in range(grid.n)]
    diag, off = hamiltonian_bands(grid, potential, mass)
    banded = [diag[j] * psi[j] for j in range(grid.n)]
    for j in range(grid.n):
        if j > 0:
            banded[j] += off * psi[j - 1]
        if j < grid.n - 1:
            banded[j] += off * psi[j + 1]
    direct = hamiltonian(grid, psi, potential, mass)
    for a, b in zip(banded, direct):
        assert abs(a - b) <= 1e-12 * max(abs(b), 1e-30)


def test_a_grid_refuses_a_spacing_that_is_not_positive():
    with pytest.raises(ValueError):
        Grid(0.0, 0.0, 10)
    with pytest.raises(ValueError):
        Grid(0.0, 1.0, 2)
