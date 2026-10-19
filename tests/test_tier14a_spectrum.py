"""Tier 14a, M2 sprint five: the spectrum of a Hermitian operator with proven enclosures, and
exp(-i t a / scale) with its error bound (engine/tier14a_waves_of_matter/spectrum.py).

Each known answer is an exact value or a closed form; each enclosure is read from its Quantity
range, whose ends are binary64 numbers rounded outward (A0.8).
"""

import math

import pytest

from engine.tier0_kinematics_scalar.quantity import SECOND, DimensionError, Quantity
from engine.tier3_energy.units import JOULE
from engine.tier14a_waves_of_matter.complex_disc import ComplexDisc
from engine.tier14a_waves_of_matter.operators import Operator
from engine.tier14a_waves_of_matter.spectrum import eigenvalue_enclosures, evolution


def _d(re, im=0.0, radius=0.0):
    return ComplexDisc(re, im, radius)


def _pauli_z():
    return Operator([[_d(1.0), _d(0.0)], [_d(0.0), _d(-1.0)]])


def _pauli_x():
    return Operator([[_d(0.0), _d(1.0)], [_d(1.0), _d(0.0)]])


def _encloses(q, value):
    return q.lower <= value <= q.upper


def test_a_non_hermitian_centre_is_refused_naming_a_14a_10():
    skew = Operator([[_d(0.0), _d(0.0, 1.0)], [_d(0.0, 1.0), _d(0.0)]])
    # a_12 = i and a_21 = i: the centre is not Hermitian, since a_21 should be -i
    with pytest.raises(ValueError, match="A14a.10"):
        eigenvalue_enclosures(skew)


def test_the_pauli_spectra_and_the_degenerate_identity_enclose_their_known_eigenvalues():
    for h in (_pauli_x(), _pauli_z()):
        values = eigenvalue_enclosures(h)
        assert _encloses(values[0], -1.0) and _encloses(values[1], 1.0)
    identity = Operator([[_d(1.0 if i == j else 0.0) for j in range(3)] for i in range(3)])
    assert all(_encloses(q, 1.0) for q in eigenvalue_enclosures(identity))


def test_a_complex_hermitian_two_by_two_has_eigenvalues_plus_and_minus_one_over_root_two():
    h = Operator([[_d(0.5), _d(0.3, -0.4)], [_d(0.3, 0.4), _d(-0.5)]])
    low, high = eigenvalue_enclosures(h)
    root = 1.0 / math.sqrt(2.0)
    assert _encloses(low, -root) and _encloses(high, root)


def test_the_tridiagonal_toeplitz_spectrum_encloses_two_minus_two_cos_k_pi_over_n_plus_one():
    n = 8
    t = Operator(
        [[_d(2.0 if i == j else (-1.0 if abs(i - j) == 1 else 0.0)) for j in range(n)] for i in range(n)]
    )
    values = eigenvalue_enclosures(t)
    for k, q in enumerate(values, start=1):
        exact = 2.0 - 2.0 * math.cos(k * math.pi / (n + 1))
        assert _encloses(q, exact) or abs(q.value - exact) < 1e-15
        assert q.upper - q.lower < 1e-13


def test_the_radii_of_the_entries_widen_each_enclosure_by_the_frobenius_norm_of_the_radii():
    centre = Operator([[_d(0.5), _d(0.3, -0.4)], [_d(0.3, 0.4), _d(-0.5)]])
    widened = Operator([[_d(0.5, 0.0, 1e-3), _d(0.3, -0.4)], [_d(0.3, 0.4), _d(-0.5)]])
    base = eigenvalue_enclosures(centre)
    grown = eigenvalue_enclosures(widened)
    for b, g in zip(base, grown):  # Weyl: each end moves by the Frobenius norm 1e-3 of the radii
        assert g.lower <= b.lower - 1e-3 + 1e-15
        assert g.upper >= b.upper + 1e-3 - 1e-15


def test_evolution_of_sigma_z_encloses_the_closed_form_and_declares_its_error():
    # exp(-i (pi/2) sigma_z / 2) = diag(e^{-i pi/4}, e^{i pi/4}), with the scale 2 and time pi/2
    u, error = evolution(_pauli_z(), math.pi / 2, 2.0)
    expected = {(0, 0): complex(math.cos(-math.pi / 4), math.sin(-math.pi / 4)),
                (1, 1): complex(math.cos(math.pi / 4), math.sin(math.pi / 4))}
    for (i, j), value in expected.items():
        entry = u[i][j]
        assert abs(complex(entry.re, entry.im) - value) <= entry.radius + 1e-16
    assert error.value < 1e-12
    assert error.upper >= max(abs(complex(u[i][j].re, u[i][j].im) - expected.get((i, j), 0j))
                              for i in range(2) for j in range(2))


def test_a_time_whose_exponent_is_not_dimensionless_is_refused_naming_a_14a_11():
    energy = Operator([[ComplexDisc(1.0, 0.0, 0.0, JOULE), ComplexDisc(0.0, 0.0, 0.0, JOULE)],
                       [ComplexDisc(0.0, 0.0, 0.0, JOULE), ComplexDisc(-1.0, 0.0, 0.0, JOULE)]])
    with pytest.raises(DimensionError, match="A14a.11"):
        evolution(energy, Quantity(1.0, SECOND), 1.0)
    u, _ = evolution(energy, Quantity(1.0, SECOND), Quantity(1.0, JOULE * SECOND))
    assert u.size == 2


