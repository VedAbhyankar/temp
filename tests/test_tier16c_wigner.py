"""Tier 16c: the composition of boosts as a 4 x 4 matrix product, its polar decomposition into a boost times a rotation
(the Wigner rotation), and the closed form for perpendicular boosts, every number a quantity with its range
(wigner.py, groups.py)."""

import math

import pytest

from engine.tier0_kinematics_scalar.quantity import METRE, METRE_PER_SECOND, Quantity
from engine.tier1_vectors.vector import Vector
from engine.tier13b_relativity.lorentz import Boost
from engine.tier13b_relativity.spacetime import C, FourVector
from engine.tier16c_thomas.groups import SO3, Lorentz, boost, boost_generator, generator
from engine.tier16c_thomas.wigner import (
    polar_decomposition,
    wigner_angle_perpendicular,
    wigner_axis,
    wigner_cosine,
    wigner_rotation,
)


def d(x):
    """A dimensionless quantity with radius 0: the number given exactly as binary64."""
    return Quantity(float(x), boost.__globals__["DIMENSIONLESS"])


def encloses(q, value):
    return q.lower <= value <= q.upper


def test_the_wigner_angle_of_two_perpendicular_boosts_at_point_six_is_two_arctan_one_ninth():
    angle = wigner_angle_perpendicular((d(0.6), d(0), d(0)), (d(0), d(0.6), d(0)))
    assert encloses(angle, 2 * math.atan(1 / 9))
    assert angle.upper - angle.lower < 1e-14  # the proven range is at the rounding of the arithmetic


def test_the_closed_form_matches_the_matrix_product_for_perpendicular_boosts():
    for b1, b2 in [(0.6, 0.6), (0.3, 0.8), (0.9, 0.2), (0.5, 0.99)]:
        cos_matrix = wigner_cosine((d(b1), d(0), d(0)), (d(0), d(b2), d(0)))
        angle = wigner_angle_perpendicular((d(b1), d(0), d(0)), (d(0), d(b2), d(0)))
        assert encloses(cos_matrix, math.cos(angle.value)), (b1, b2)


def test_the_angle_of_perpendicular_boosts_lies_in_zero_to_half_pi():
    # gamma beta = sqrt(gamma^2 - 1) < gamma + 1, so tan(theta/2) < 1: the range is [0, pi/2) (wigner.py)
    for b1 in (0.01, 0.3, 0.7, 0.999):
        for b2 in (0.01, 0.5, 0.9, 0.9999):
            angle = wigner_angle_perpendicular((d(b1), d(0), d(0)), (d(0), d(b2), d(0)))
            assert 0.0 <= angle.lower and angle.upper < math.pi / 2


def test_the_composition_is_a_boost_times_a_rotation():
    beta1 = (d(0.4), d(0.1), d(0.0))
    beta2 = (d(0.2), d(-0.5), d(0.3))
    beta_total, rotation_part = wigner_rotation(beta1, beta2)
    product = boost(beta2).compose(boost(beta1))
    rebuilt = boost(beta_total).compose(Lorentz(_embed(rotation_part)))
    for i in range(4):
        for j in range(4):
            entry = rebuilt.matrix[i][j] - product.matrix[i][j]
            assert max(abs(entry.lower), abs(entry.upper)) < 1e-12


def test_the_boost_matrix_agrees_with_13b_lorentz_boost_at_point_six():
    zero = Quantity(0.0, METRE_PER_SECOND)
    v = Vector(0.6 * C, zero, zero)  # C is a quantity of m/s; 0.6 C the boost's velocity
    seen = Boost(velocity=v).four_vector(
        FourVector.of(Quantity(2.0, METRE), Vector(Quantity(1.0, METRE), Quantity(3.0, METRE), Quantity(0.0, METRE)))
    )
    mine = boost((d(0.6), d(0), d(0))).act((d(2.0), d(1.0), d(3.0), d(0.0)))  # (ct, x, y, z) in metres

    def number(q):
        return (q / Quantity(1.0, METRE)).value  # 13b's ranges: the nominal midpoint, its radius is ~1e-15

    assert number(seen.time_part) == pytest.approx(mine[0].value, rel=1e-12)
    assert number(seen.space_part[0]) == pytest.approx(mine[1].value, rel=1e-12)
    assert number(seen.space_part[1]) == pytest.approx(mine[2].value, rel=1e-12)


def test_the_generators_are_the_rotation_and_boost_one_parameter_subgroups():
    expo = SO3.about(2, 0.7).matrix
    assert expo[0][1].value == pytest.approx(-math.sin(0.7), abs=1e-15)
    assert expo[1][0].value == pytest.approx(math.sin(0.7), abs=1e-15)
    # K_x squares to diag(1, 1, 0, 0) on the (0, x) block, so exp(psi K_x) = cosh(psi) 1 + sinh(psi) K_x there:
    # the boost of rapidity psi along x has gamma = cosh(psi) and gamma beta = sinh(psi), beta = tanh(psi).
    psi = 0.3
    k = boost_generator(0)
    kk = tuple(tuple(sum(k[i][m] * k[m][j] for m in range(4)) for j in range(4)) for i in range(4))
    assert kk[0][0] == 1.0 and kk[1][1] == 1.0 and kk[2][2] == 0.0
    expo_boost = boost((d(math.tanh(psi)), d(0.0), d(0.0))).matrix
    assert expo_boost[0][0].value == pytest.approx(math.cosh(psi), rel=1e-12)
    assert expo_boost[0][1].value == pytest.approx(-math.sinh(psi), rel=1e-12)  # 13b's passive sign: -gamma beta
    assert generator(0)[1][2] == -1.0 and generator(0)[2][1] == 1.0


def test_the_inverse_undoes_the_composition():
    r = SO3.about(0, 0.4).compose(SO3.about(1, -0.9))
    back = r.compose(r.inverse())
    for i in range(3):
        for j in range(3):
            entry = back.matrix[i][j] - (1.0 if i == j else 0.0)
            assert max(abs(entry.lower), abs(entry.upper)) < 1e-12


def test_the_polar_decomposition_of_a_pure_boost_has_the_identity_rotation():
    beta, rotation_part = polar_decomposition(boost((d(0.3), d(-0.2), d(0.1))))
    for got, want in zip(beta, (0.3, -0.2, 0.1)):
        assert encloses(got, want) or abs(got.value - want) < 1e-15
    for i in range(3):
        for j in range(3):
            entry = rotation_part.matrix[i][j] - (1.0 if i == j else 0.0)
            assert max(abs(entry.lower), abs(entry.upper)) < 1e-12


def test_the_wigner_axis_of_the_perpendicular_pair_points_along_the_cross_product_of_the_boosts():
    # beta1 = 0.6 x_hat, then beta2 = eps y_hat: the axis of R = exp(theta n.J) is +z_hat (13b's passive sign); the
    # rest frame's turn, R^-1, is -z_hat, along a x v (thomas.py, "The sense of the precession")
    axis = wigner_axis((d(0.6), d(0), d(0)), (d(0), d(1e-3), d(0)))
    assert axis[2].value > 0.0
    assert abs(axis[0].value) < 1e-15 and abs(axis[1].value) < 1e-15


def _embed(r):
    """The 4 x 4 Lorentz matrix of a spatial rotation: the time row and column are the identity's."""
    zero, one = d(0.0), d(1.0)
    return ((one, zero, zero, zero),) + tuple((zero,) + tuple(row) for row in r.matrix)
