"""Tier 14a's operators (M2, sprint four, audit 14a D1, D13): a matrix of complex discs acting on
states, with its products, adjoint, commutator, tensor product, Hermitian test and expectation
value, each enclosing the exact result (A14a.9 for a state of the wrong size). The checks are exact,
in Fraction: the Pauli algebra of 14c's spins is an identity between stored numbers."""

import random
from fractions import Fraction

import pytest

from engine.tier14a_waves_of_matter.complex_disc import ComplexDisc
from engine.tier14a_waves_of_matter.complex_vector import ComplexVector
from engine.tier14a_waves_of_matter.operators import (
    Operator,
    adjoint,
    apply,
    commutator,
    expectation,
    is_hermitian,
    product,
    tensor,
)


def _exact_point(rng, disc):
    while True:
        p = Fraction(rng.uniform(-1.0, 1.0))
        q = Fraction(rng.uniform(-1.0, 1.0))
        if p * p + q * q <= 1:
            break
    return (
        Fraction(disc.re) + Fraction(disc.radius) * p,
        Fraction(disc.im) + Fraction(disc.radius) * q,
    )


def _mul(a, b):
    return (a[0] * b[0] - a[1] * b[1], a[0] * b[1] + a[1] * b[0])


def _add(a, b):
    return (a[0] + b[0], a[1] + b[1])


def _in(point, disc):
    dr = point[0] - Fraction(disc.re)
    di = point[1] - Fraction(disc.im)
    return dr * dr + di * di <= Fraction(disc.radius) ** 2


def _pauli():
    """The Pauli matrices as operators of exact discs (their entries are stored numbers)."""
    sx = Operator([[ComplexDisc(0.0), ComplexDisc(1.0)], [ComplexDisc(1.0), ComplexDisc(0.0)]])
    sy = Operator([[ComplexDisc(0.0), ComplexDisc(0.0, -1.0)], [ComplexDisc(0.0, 1.0), ComplexDisc(0.0)]])
    sz = Operator([[ComplexDisc(1.0), ComplexDisc(0.0)], [ComplexDisc(0.0), ComplexDisc(-1.0)]])
    return sx, sy, sz


def _random_operator(rng, n, radius):
    return Operator(
        [
            [ComplexDisc(rng.uniform(-1, 1), rng.uniform(-1, 1), radius) for _ in range(n)]
            for _ in range(n)
        ]
    )


def test_the_pauli_matrices_satisfy_sigma_x_sigma_y_minus_sigma_y_sigma_x_equals_two_i_sigma_z():
    # sigma_x sigma_y - sigma_y sigma_x = 2 i sigma_z, an identity between stored numbers: radius 0
    sx, sy, sz = _pauli()
    lhs = commutator(sx, sy)
    for i in range(2):
        for j in range(2):
            entry = lhs[i][j]
            target = sz[i][j]
            expected = complex(0.0, 2.0) * complex(target.re, target.im)
            assert (entry.re, entry.im) == (expected.real, expected.imag)
            assert entry.radius == 0.0


def test_the_square_of_each_pauli_matrix_is_the_identity_exactly():
    for sigma in _pauli():
        square = product(sigma, sigma)
        for i in range(2):
            for j in range(2):
                expected = 1.0 if i == j else 0.0
                assert (square[i][j].re, square[i][j].im) == (expected, 0.0)
                assert square[i][j].radius == 0.0


def test_random_products_of_enclosed_matrices_hold_the_exact_products_of_their_points():
    rng = random.Random(41)
    for _ in range(40):
        a = _random_operator(rng, 3, rng.uniform(0, 0.2))
        b = _random_operator(rng, 3, rng.uniform(0, 0.2))
        out = product(a, b)
        points_a = [[_exact_point(rng, a[i][j]) for j in range(3)] for i in range(3)]
        points_b = [[_exact_point(rng, b[i][j]) for j in range(3)] for i in range(3)]
        for i in range(3):
            for j in range(3):
                total = (Fraction(0), Fraction(0))
                for k in range(3):
                    total = _add(total, _mul(points_a[i][k], points_b[k][j]))
                assert _in(total, out[i][j])


def test_applying_an_enclosed_matrix_holds_the_exact_image_of_each_point_of_the_state():
    rng = random.Random(42)
    a = _random_operator(rng, 4, 0.1)
    u = ComplexVector([ComplexDisc(rng.uniform(-1, 1), rng.uniform(-1, 1), 0.05) for _ in range(4)])
    image = apply(a, u)
    points_a = [[_exact_point(rng, a[i][j]) for j in range(4)] for i in range(4)]
    points_u = [_exact_point(rng, z) for z in u]
    for i in range(4):
        total = (Fraction(0), Fraction(0))
        for j in range(4):
            total = _add(total, _mul(points_a[i][j], points_u[j]))
        assert _in(total, image[i])


def test_the_adjoint_is_the_conjugate_transpose_of_the_entries():
    rng = random.Random(43)
    a = _random_operator(rng, 3, 0.0)
    dagger = adjoint(a)
    for i in range(3):
        for j in range(3):
            assert (dagger[i][j].re, dagger[i][j].im) == (a[j][i].re, -a[j][i].im)


def test_the_tensor_product_of_two_pauli_matrices_is_the_kronecker_product():
    sx, _, sz = _pauli()
    out = tensor(sx, sz)  # 4 x 4: sigma_x (x) sigma_z, with entries (i k, j l) = sx_ij sz_kl
    assert len(out) == 4
    for i in range(2):
        for k in range(2):
            for j in range(2):
                for l in range(2):
                    expected = sx[i][j].re * sz[k][l].re
                    assert out[i * 2 + k][j * 2 + l].re == expected
                    assert out[i * 2 + k][j * 2 + l].radius == 0.0


def test_the_commutator_is_the_difference_of_the_two_products():
    rng = random.Random(44)
    a = _random_operator(rng, 2, 0.01)
    b = _random_operator(rng, 2, 0.01)
    c = commutator(a, b)
    ab, ba = product(a, b), product(b, a)
    for i in range(2):
        for j in range(2):
            for k in range(2):
                assert c[i][j].radius >= 0.0
    # every exact commutator of points lies within c
    points_a = [[_exact_point(rng, a[i][j]) for j in range(2)] for i in range(2)]
    points_b = [[_exact_point(rng, b[i][j]) for j in range(2)] for i in range(2)]
    for i in range(2):
        for j in range(2):
            ab_pt = (Fraction(0), Fraction(0))
            ba_pt = (Fraction(0), Fraction(0))
            for k in range(2):
                ab_pt = _add(ab_pt, _mul(points_a[i][k], points_b[k][j]))
                ba_pt = _add(ba_pt, _mul(points_b[i][k], points_a[k][j]))
            diff = (ab_pt[0] - ba_pt[0], ab_pt[1] - ba_pt[1])
            assert _in(diff, c[i][j])
            assert ab[i][j].radius >= 0.0 and ba[i][j].radius >= 0.0


def test_a_hermitian_matrix_is_recognised_and_a_non_hermitian_one_is_not():
    sx, sy, sz = _pauli()
    assert all(is_hermitian(s) for s in (sx, sy, sz))
    skew = Operator([[ComplexDisc(0.0), ComplexDisc(1.0)], [ComplexDisc(-1.0), ComplexDisc(0.0)]])
    assert not is_hermitian(skew)


def test_the_expectation_of_sigma_z_in_the_up_state_is_one_and_a_hermitian_value_is_real():
    _, sy, sz = _pauli()
    up = ComplexVector([ComplexDisc(1.0), ComplexDisc(0.0)])
    value = expectation(up, sz)
    assert (value.re, value.im, value.radius) == (1.0, 0.0, 0.0)
    # a state with components of radius 1e-3: <u, H u> for Hermitian H is real, so its imaginary
    # part's disc holds 0, and the imaginary centre lies within the radius of 0
    rng = random.Random(45)
    state = ComplexVector([ComplexDisc(rng.uniform(-1, 1), rng.uniform(-1, 1), 1e-3) for _ in range(2)])
    real_value = expectation(state, sy)
    assert abs(real_value.im) <= real_value.radius


def test_an_operator_applied_to_a_state_of_another_size_is_refused_naming_a_14a_9():
    sz = _pauli()[2]
    with pytest.raises(ValueError, match="A14a.9"):
        apply(sz, ComplexVector([ComplexDisc(1.0)] * 3))
