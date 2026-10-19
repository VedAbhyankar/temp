"""Tier 16c: the composition of boosts as a 4 x 4 matrix product, its polar decomposition into a boost times a
rotation (the Wigner rotation), and the closed form for perpendicular boosts (wigner.py, groups.py)."""

import math

import pytest

from engine.tier0_kinematics_scalar.quantity import METRE, METRE_PER_SECOND, Quantity
from engine.tier1_vectors.vector import Vector
from engine.tier13b_relativity.lorentz import Boost
from engine.tier13b_relativity.spacetime import C, FourVector
from engine.tier16c_thomas.groups import SO3, Lorentz, boost, boost_generator, generator, rotation
from engine.tier16c_thomas.wigner import polar_decomposition, wigner_angle, wigner_angle_perpendicular, wigner_rotation


def test_the_wigner_angle_of_two_perpendicular_boosts_at_point_six_is_two_arctan_one_ninth():
    # gamma = 1.25: tan(theta/2) = (0.75 x 1.25)^2 / 2.25^2 = 1/9, theta = 0.221314... rad
    assert wigner_angle((0.6, 0.0, 0.0), (0.0, 0.6, 0.0)) == pytest.approx(2 * math.atan(1 / 9), rel=1e-12)


def test_the_closed_form_matches_the_matrix_product_for_perpendicular_boosts():
    for b1, b2 in [(0.6, 0.6), (0.3, 0.8), (0.9, 0.2), (0.5, 0.99)]:
        matrix = wigner_angle((b1, 0.0, 0.0), (0.0, b2, 0.0))
        closed = wigner_angle_perpendicular((b1, 0.0, 0.0), (0.0, b2, 0.0))
        assert matrix == pytest.approx(closed, rel=1e-9, abs=1e-14), (b1, b2)


def test_the_angle_of_perpendicular_boosts_lies_in_zero_to_half_pi():
    # gamma beta = sqrt(gamma^2 - 1) < gamma + 1, so tan(theta/2) < 1: the range is [0, pi/2) (wigner.py)
    for b1 in (0.01, 0.3, 0.7, 0.999):
        for b2 in (0.01, 0.5, 0.9, 0.9999):
            angle = wigner_angle_perpendicular((b1, 0.0, 0.0), (0.0, b2, 0.0))
            assert 0.0 <= angle < math.pi / 2


def test_the_composition_is_a_boost_times_a_rotation():
    beta1, beta2 = (0.4, 0.1, 0.0), (0.2, -0.5, 0.3)
    beta_total, rotation_part = wigner_rotation(beta1, beta2)
    product = boost(beta2).compose(boost(beta1))
    rebuilt = boost(beta_total).compose(Lorentz(_embed(rotation_part)))
    for i in range(4):
        for j in range(4):
            assert rebuilt.matrix[i][j] == pytest.approx(product.matrix[i][j], abs=1e-12)


def test_the_boost_matrix_agrees_with_13b_lorentz_boost_at_point_six():
    zero = Quantity(0.0, METRE_PER_SECOND)
    v = Vector(0.6 * C, zero, zero)  # C is a quantity of m/s; 0.6 C the boost's velocity
    seen = Boost(velocity=v).four_vector(
        FourVector.of(Quantity(2.0, METRE), Vector(Quantity(1.0, METRE), Quantity(3.0, METRE), Quantity(0.0, METRE)))
    )
    mine = boost((0.6, 0.0, 0.0)).act((2.0, 1.0, 3.0, 0.0))  # the 4-tuple (ct, x, y, z) in metres

    def number(q):
        return (q / Quantity(1.0, METRE)).value  # 13b's ranges: the nominal midpoint, its radius is ~1e-15

    assert number(seen.time_part) == pytest.approx(mine[0], rel=1e-12)
    assert number(seen.space_part[0]) == pytest.approx(mine[1], rel=1e-12)
    assert number(seen.space_part[1]) == pytest.approx(mine[2], rel=1e-12)


def test_the_rotation_generators_exponentiate_to_the_rotations_and_the_boost_generator_to_a_boost():
    angle = 0.7
    expo = SO3.about(2, angle).matrix
    assert expo[0][1] == pytest.approx(-math.sin(angle), abs=1e-15)
    assert expo[1][0] == pytest.approx(math.sin(angle), abs=1e-15)
    # K_x squares to diag(1, 1, 0, 0) on the (0, x) block, so exp(psi K_x) = cosh(psi) 1 + sinh(psi) K_x there:
    # the boost of rapidity psi along x has gamma = cosh(psi) and gamma beta = sinh(psi), beta = tanh(psi).
    psi = 0.3
    k = boost_generator(0)
    kk = tuple(tuple(sum(k[i][m] * k[m][j] for m in range(4)) for j in range(4)) for i in range(4))
    assert kk[0][0] == 1.0 and kk[1][1] == 1.0 and kk[2][2] == 0.0
    expo = boost((math.tanh(psi), 0.0, 0.0)).matrix
    assert expo[0][0] == pytest.approx(math.cosh(psi), rel=1e-12)
    assert expo[0][1] == pytest.approx(-math.sinh(psi), rel=1e-12)  # 13b's passive sign: -gamma beta
    assert generator(0)[1][2] == -1.0 and generator(0)[2][1] == 1.0


def test_the_inverse_undoes_the_composition():
    r = SO3.about(0, 0.4).compose(SO3.about(1, -0.9))
    back = r.compose(r.inverse())
    for i in range(3):
        for j in range(3):
            assert back.matrix[i][j] == pytest.approx(1.0 if i == j else 0.0, abs=1e-12)


def test_the_polar_decomposition_of_a_pure_boost_has_the_identity_rotation():
    beta, rotation_part = polar_decomposition(boost((0.3, -0.2, 0.1)))
    assert beta == pytest.approx((0.3, -0.2, 0.1), abs=1e-12)
    for i in range(3):
        for j in range(3):
            assert rotation_part.matrix[i][j] == pytest.approx(1.0 if i == j else 0.0, abs=1e-12)


def _embed(r):
    return ((1.0, 0.0, 0.0, 0.0),) + tuple((0.0,) + tuple(row) for row in r.matrix)


def test_rotation_embeds_the_spatial_block():
    # The rotation about z by 0.5 acts on (x, y): its spatial block's (1, 0) entry is sin 0.5 (rows of SO3)
    embedded = rotation(2, 0.5).matrix
    assert embedded[0] == (1.0, 0.0, 0.0, 0.0)
    assert embedded[2][1] == pytest.approx(math.sin(0.5), abs=1e-15)
    assert embedded[1][2] == pytest.approx(-math.sin(0.5), abs=1e-15)
