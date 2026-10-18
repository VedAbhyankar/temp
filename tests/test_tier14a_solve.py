"""Tier 14a's solve with a proven error (audit 14a D2, G2; M2 sprint five): the Thomas solve of
(I + i tau H) x = b, with the residual b - A x computed in discs, and its l2 upper end as the error
bound (A14a.2). The reference is the exact rational step, solved in Fraction, on the same stored
band numbers; the bound is checked against it, with no tolerance in the comparison."""

import math
from fractions import Fraction

import pytest

from engine.tier14a_waves_of_matter.complex_disc import ComplexDisc
from engine.tier14a_waves_of_matter.complex_vector import ComplexVector
from engine.tier14a_waves_of_matter.constants import HBAR
from engine.tier14a_waves_of_matter.grid import Grid, hamiltonian_bands
from engine.tier14a_waves_of_matter.schrodinger import crank_nicolson_step_with_bound, solve_shifted

NM = 1e-9
MASS = 9.1093837015e-31


def _cmul(a, b):
    return (a[0] * b[0] - a[1] * b[1], a[0] * b[1] + a[1] * b[0])


def _cadd(a, b):
    return (a[0] + b[0], a[1] + b[1])


def _csub(a, b):
    return (a[0] - b[0], a[1] - b[1])


def _cdiv(a, b):
    d = b[0] * b[0] + b[1] * b[1]
    return ((a[0] * b[0] + a[1] * b[1]) / d, (a[1] * b[0] - a[0] * b[1]) / d)


def _exact_thomas(lower, diag, upper, rhs):
    """The solution of a tridiagonal system in Fraction complex pairs, by the Thomas algorithm
    (exact in rational arithmetic, so the reference has no rounding)."""
    n = len(diag)
    c = [(Fraction(0), Fraction(0))] * n
    d = [(Fraction(0), Fraction(0))] * n
    pivot = diag[0]
    c[0] = _cdiv(upper[0], pivot)
    d[0] = _cdiv(rhs[0], pivot)
    for i in range(1, n):
        pivot = _csub(diag[i], _cmul(lower[i], c[i - 1]))
        c[i] = _cdiv(upper[i], pivot) if i < n - 1 else (Fraction(0), Fraction(0))
        d[i] = _cdiv(_csub(rhs[i], _cmul(lower[i], d[i - 1])), pivot)
    x = [(Fraction(0), Fraction(0))] * n
    x[n - 1] = d[n - 1]
    for i in range(n - 2, -1, -1):
        x[i] = _csub(d[i], _cmul(c[i], x[i + 1]))
    return x


def _exact(z):
    return (Fraction(z.real), Fraction(z.imag))


def _setup(points=99, tau_emax=25.0):
    """The 99-point box of the audit, the step of tau E_max = 25, and the stored bands of the step."""
    grid = Grid(-0.5 * points * 0.1 * NM, 0.1 * NM, points)
    potential = [0.0] * points
    diag, off = hamiltonian_bands(grid, potential, MASS)
    e_max = 2.0 * HBAR.value**2 / (MASS * grid.dx**2)
    tau = tau_emax / e_max
    lower = [1j * tau * off] * points
    upper = [1j * tau * off] * points
    left = [1.0 + 1j * tau * d for d in diag]
    # the right side (1 - i tau H) applied to a packet of stored numbers
    psi = [complex(math.exp(-((j - points / 2) * 0.1) ** 2 / 4.0), 0.0) for j in range(points)]
    right = [psi[j] - 1j * tau * (diag[j] * psi[j]) - 1j * tau * off * (
        (psi[j - 1] if j > 0 else 0j) + (psi[j + 1] if j < points - 1 else 0j)
    ) for j in range(points)]
    return grid, lower, left, upper, right


def test_the_float_solve_with_its_residual_bound_encloses_the_exact_rational_step():
    grid, lower, left, upper, right = _setup(99, 25.0)
    rhs = ComplexVector([ComplexDisc(z.real, z.imag) for z in right])
    x_float, bound = solve_shifted(lower, left, upper, rhs)
    exact = _exact_thomas(
        [_exact(z) for z in lower],
        [_exact(z) for z in left],
        [_exact(z) for z in upper],
        [_exact(z) for z in right],
    )
    error_sq = sum((exact[j][0] - Fraction(x_float[j].real)) ** 2 + (exact[j][1] - Fraction(x_float[j].imag)) ** 2
                   for j in range(len(right)))
    assert error_sq <= Fraction(bound) ** 2  # the l2 error lies within the bound (A14a.2)
    assert bound < 1e-10  # a few u on each of the 99 entries, a tight figure


def test_the_solve_refuses_a_matrix_that_is_not_i_plus_i_times_a_real_symmetric_one():
    grid, lower, left, upper, right = _setup(9, 1.0)
    rhs = ComplexVector([ComplexDisc(z.real, z.imag) for z in right])
    bad = list(left)
    bad[3] = 1.5 + 1j * bad[3].imag  # the real part must be exactly 1
    with pytest.raises(ValueError, match="A14a.2"):
        solve_shifted(lower, bad, upper, rhs)


def test_the_step_with_its_bound_returns_the_float_state_and_the_bound_of_its_residual():
    grid = Grid(-15.0 * NM, 0.15 * NM, 201)
    potential = [1e-22 * (grid.position(j) / NM) ** 2 for j in range(grid.n)]
    sigma = 1.0 * NM
    norm = (2.0 * math.pi * sigma * sigma) ** -0.25
    psi = [norm * math.exp(-(x * x) / (4.0 * sigma * sigma)) + 0j for x in grid.points()]
    dt = 2.0 * MASS * sigma * sigma / HBAR.value / 400.0
    state, bound = crank_nicolson_step_with_bound(grid, psi, potential, MASS, dt)
    assert len(state) == grid.n
    relative = bound / math.sqrt(sum(abs(p) ** 2 for p in psi))  # the amplitudes are about 10^4
    assert 0.0 < relative < 1e-13  # a few u per point, relative to the state's l2 norm
