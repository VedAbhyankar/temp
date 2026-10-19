"""Tier 14b.5: orbitals in three dimensions, the spherical harmonics, the full psi_nlm and its density.

Tier 14b gives each level's radial function alone. Its wave function depends on r only, so it cannot say where in
space the electron of a 2p state is found, or why a p state has two lobes along an axis. The trigger test below
states that fact in 14b's own vocabulary: the density of 2p_z on the z axis is positive and the same on both sides,
and it is zero on the plane z = 0, where the radial function alone gives the same value in every direction.
"""

import math

import pytest

from engine.tier14b_atom import orbital
from engine.tier14b_atom.angular import (
    gauss_legendre,
    harmonic_value,
    ladder_checks,
    real_orbital,
    sphere_gram,
    spherical_harmonic,
)
from simulation.orbital_readings import probability_density

SAMPLE_ANGLES = [(0.3, 0.2), (1.1, 2.5), (2.0, -1.3), (2.9, 4.4)]


def test_a_2p_electron_has_two_equal_lobes_on_the_z_axis_and_none_on_the_plane():
    up = probability_density(2, 1, 0, 0.0, 0.0, 3.0)
    down = probability_density(2, 1, 0, 0.0, 0.0, -3.0)
    side = probability_density(2, 1, 0, 3.0, 0.0, 0.0)
    assert up > 0.0
    assert down == pytest.approx(up, rel=1e-9)  # the two lobes are equal
    assert side == pytest.approx(0.0, abs=1e-30)  # the node of p_z on the plane z = 0


def test_the_harmonics_match_their_closed_forms():
    theta, phi = 0.7, 0.3
    assert harmonic_value(0, 0, theta, phi) == pytest.approx(1.0 / math.sqrt(4.0 * math.pi), rel=1e-14)
    assert harmonic_value(1, 0, theta, phi) == pytest.approx(
        math.sqrt(3.0 / (4.0 * math.pi)) * math.cos(theta), rel=1e-14
    )
    expected_11 = -math.sqrt(3.0 / (8.0 * math.pi)) * math.sin(theta) * complex(math.cos(phi), math.sin(phi))
    assert harmonic_value(1, 1, theta, phi) == pytest.approx(expected_11, rel=1e-14)  # the Condon-Shortley sign
    assert harmonic_value(1, -1, theta, phi) == pytest.approx(-expected_11.conjugate(), rel=1e-14)
    assert harmonic_value(2, 0, theta, phi) == pytest.approx(
        math.sqrt(5.0 / (16.0 * math.pi)) * (3.0 * math.cos(theta) ** 2 - 1.0), rel=1e-14
    )


def test_the_2p_z_harmonic_holds_zero_on_the_plane_by_its_enclosure():
    z = spherical_harmonic(1, 0, math.pi / 2, 0.0)
    assert abs(z.re) <= z.radius and abs(z.im) <= z.radius  # the disc contains 0 as well as its centre


@pytest.mark.parametrize("theta,phi", SAMPLE_ANGLES)
def test_the_addition_theorem_holds_by_the_enclosures_for_l_up_to_3(theta, phi):
    for l in range(4):
        total = 0.0
        slack = 0.0
        for m in range(-l, l + 1):
            z = spherical_harmonic(l, m, theta, phi)
            total += abs(complex(z.re, z.im)) ** 2
            slack += 2.0 * abs(complex(z.re, z.im)) * z.radius + z.radius * z.radius
        assert abs(total - (2 * l + 1) / (4.0 * math.pi)) <= slack + 1e-15


@pytest.mark.parametrize("l,m", [(1, 0), (2, 1), (3, -2)])
def test_each_harmonic_is_bounded_by_its_addition_theorem_range(l, m):
    bound = math.sqrt((2 * l + 1) / (4.0 * math.pi))
    for theta, phi in SAMPLE_ANGLES:
        z = spherical_harmonic(l, m, theta, phi)
        assert abs(complex(z.re, z.im)) <= bound + z.radius


@pytest.mark.parametrize("l", [0, 1, 2, 3])
def test_the_ladder_operators_satisfy_their_identities_with_hbar_one(l):
    checks = ladder_checks(l)
    assert all(checks.values()), checks


def test_a_polar_angle_outside_zero_to_pi_is_refused():
    with pytest.raises(ValueError, match="A14b.8"):
        spherical_harmonic(1, 0, -0.1, 0.0)


def test_the_real_orbitals_match_their_closed_forms():
    theta, phi = 0.9, 2.1
    s, c = math.sin(theta), math.cos(theta)
    expected = {
        "p_x": math.sqrt(3 / (4 * math.pi)) * s * math.cos(phi),
        "p_y": math.sqrt(3 / (4 * math.pi)) * s * math.sin(phi),
        "p_z": math.sqrt(3 / (4 * math.pi)) * c,
        "d_z2": math.sqrt(5 / (16 * math.pi)) * (3 * c * c - 1),
        "d_xz": math.sqrt(15 / (4 * math.pi)) * s * c * math.cos(phi),
        "d_yz": math.sqrt(15 / (4 * math.pi)) * s * c * math.sin(phi),
        "d_x2_y2": math.sqrt(15 / (16 * math.pi)) * s * s * math.cos(2 * phi),
        "d_xy": math.sqrt(15 / (4 * math.pi)) * s * s * math.sin(phi) * math.cos(phi),
    }
    for name, value in expected.items():
        assert real_orbital(name, theta, phi).re == pytest.approx(value, rel=1e-13, abs=1e-15), name


def test_gauss_legendre_is_exact_to_degree_2n_minus_1():
    for n in (3, 4):
        nodes, weights = gauss_legendre(n)
        for k in range(2 * n):
            exact = 0.0 if k % 2 else 2.0 / (k + 1)
            value = sum(w * x**k for x, w in zip(nodes, weights))
            assert value == pytest.approx(exact, abs=1e-14)


def test_the_harmonics_are_orthonormal_for_l_up_to_3_by_quadrature_with_its_error_stated():
    basis, gram, bound = sphere_gram(3, n_theta=4, n_phi=8)
    worst = 0.0
    for a in range(len(basis)):
        for b in range(len(basis)):
            target = 1.0 if a == b else 0.0
            error = abs(gram[a][b] - target)
            worst = max(worst, error)
            assert error <= bound[a][b] + 1e-14, (basis[a], basis[b], error, bound[a][b])
    assert worst < 1e-13


def test_the_radial_function_is_normalised_and_the_2p_mean_radius_is_5_a0():
    o = orbital.eigenfunction(2, 1)
    assert o.norm_gap < 1e-12  # Simpson and trapezoid sums of u^2 agree: the grid passage is resolved
    assert o.mean_radius() == pytest.approx(5.0, abs=1e-6)  # (a0 / 2)(3 n^2 - l(l+1)) = 5 a0


def test_the_full_2p_psi_has_unit_norm_and_mean_radius_5_a0_by_the_product_quadrature():
    o = orbital.eigenfunction(2, 1)
    nodes, weights = gauss_legendre(4)
    phis = [2.0 * math.pi * j / 8 for j in range(8)]
    angles = [(math.acos(x), phi, w * 2.0 * math.pi / 8) for x, w in zip(nodes, weights) for phi in phis]
    # the angular part of |psi|^2 at each angular point, for m = 0 (the 2p_z state)
    angular_weight = [(w, harmonic_value(1, 0, theta, phi)) for theta, phi, w in angles]
    angular_norm = sum(w * abs(y) ** 2 for w, y in angular_weight)
    dr = o.h
    norm = 0.0
    mean_r = 0.0
    for j in range(1, len(o.u)):
        r = j * dr
        if r >= o.r_max:
            break
        radial_sq = o.radial(r) ** 2
        weight = 2.0 if j % 2 == 0 else 4.0  # Simpson weights on the grid's interior
        shell = radial_sq * r * r * dr * weight / 3.0
        norm += shell * angular_norm
        mean_r += shell * r * angular_norm
    assert norm == pytest.approx(1.0, abs=1e-4)  # the quadrature on the grid, its error is the labelled estimate
    assert mean_r == pytest.approx(5.0, abs=1e-3)
