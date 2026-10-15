"""Tier 1, re-opening 21: the matrix of quantities, its identity, outer product and action on a
vector (audit G8, sprint 12). The reflection of Tier 1's handedness is the map I - 2 n ⊗ n.

References are Fractions of the binary64 values the engine receives, exact at every digit.
"""

import itertools
from fractions import Fraction

import pytest

from engine.tier0_kinematics_scalar.quantity import (
    DIMENSIONLESS,
    METRE,
    Dimension,
    DimensionError,
    Quantity,
    agrees,
)
from engine.tier1_vectors.handedness import reflect
from engine.tier1_vectors.matrix import Matrix
from engine.tier1_vectors.vector import AxisCountError, Vector2, Vector3

FORCE = Dimension(length=1, time=-2, mass=1)  # kg m/s², a newton
METRE_FREE = DIMENSIONLESS  # the shift σ of the test is a plain number here
X, Y = Vector3(Quantity(1.0), Quantity(0.0), Quantity(0.0)), Vector3(
    Quantity(0.0), Quantity(1.0), Quantity(0.0)
)


def test_the_reflection_I_minus_two_n_outer_n_holds_the_exact_mirror_image_of_a_vector():
    # The unit normal (X + Y)/√2 with f = binary64 of 2^-1/2; v = (1, 2, 3) m.
    # Exact: v' = v - 2 (v · n) n = (1 - 6 f², 2 - 6 f², 3) m.
    f = Fraction(2.0**-0.5)
    normal = (X + Y) * Quantity(2.0**-0.5)
    v = Vector3(Quantity(1.0, METRE), Quantity(2.0, METRE), Quantity(3.0, METRE))
    mirror = Matrix.identity(3) - 2.0 * Matrix.outer(normal, normal)
    image = mirror.apply(v)
    exact = [1 - 6 * f * f, 2 - 6 * f * f, Fraction(3)]
    for component, truth in zip(image, exact):
        assert Fraction(component.lower) <= truth <= Fraction(component.upper)
    assert image.dimension == METRE
    # the matrix image encloses the reflection of Tier 1's handedness module, too
    for component, other in zip(image, reflect(v, normal)):
        assert Fraction(component.lower) <= Fraction(other.upper)
        assert Fraction(other.lower) <= Fraction(component.upper)


def test_the_outer_product_entries_are_products_with_the_product_dimension():
    a = Vector2(Quantity(2.0, METRE), Quantity(-3.0, METRE))
    b = Vector2(Quantity(5.0, FORCE), Quantity(0.5, FORCE))
    product = Matrix.outer(a, b)
    assert product.shape == (2, 2)
    assert product.dimension == METRE * FORCE
    exact = [[Fraction(2.0) * Fraction(5.0), Fraction(2.0) * Fraction(0.5)],
             [Fraction(-3.0) * Fraction(5.0), Fraction(-3.0) * Fraction(0.5)]]  # fmt: skip
    for row, exact_row in zip(product.rows, exact):
        for entry, truth in zip(row, exact_row):
            assert Fraction(entry.lower) <= truth <= Fraction(entry.upper)


def test_the_identity_acts_as_the_identity_and_a_matrix_refuses_what_is_not_a_rectangle():
    v = Vector2(Quantity(1.5, METRE), Quantity(-2.0, METRE))
    same = Matrix.identity(2).apply(v)
    for component, original in zip(same, v):
        assert component.lower <= original.value <= component.upper
    with pytest.raises(ValueError, match="A1.29"):
        Matrix([[Quantity(1.0), Quantity(0.0)], [Quantity(1.0)]])
    with pytest.raises(DimensionError, match="A1.29"):
        Matrix([[Quantity(1.0, METRE), Quantity(0.0)], [Quantity(1.0), Quantity(0.0)]])
    with pytest.raises(AxisCountError, match="A1.29"):
        Matrix.identity(3).apply(v)


def _det3(m):
    """The exact 3 by 3 determinant of Fractions, the Leibniz sum of six products."""
    return (m[0][0] * (m[1][1] * m[2][2] - m[1][2] * m[2][1])
            - m[0][1] * (m[1][0] * m[2][2] - m[1][2] * m[2][0])
            + m[0][2] * (m[1][0] * m[2][1] - m[1][1] * m[2][0]))  # fmt: skip


def test_the_determinant_of_the_columns_is_their_triple_product_on_every_corner_of_the_box():
    # The determinant is linear in each entry, and so is the triple product in each component of
    # each vector: over the box of the ranges, both extremes lie at its 2**9 corners.
    u = Vector3(Quantity(1.0, METRE, 0.1), Quantity(2.0, METRE, 0.05), Quantity(0.5, METRE))
    v = Vector3(Quantity(0.3, METRE), Quantity(1.0, METRE, 0.01), Quantity(2.0, METRE, 0.02))
    w = Vector3(Quantity(-1.0, METRE, 0.02), Quantity(0.5, METRE), Quantity(3.0, METRE, 0.2))
    columns = (u, v, w)
    det = Matrix([[c[i] for c in columns] for i in range(3)]).determinant()
    triple = u.dot(v.cross(w))
    assert det.dimension == METRE**3
    entries = [(Fraction(c[i].lower), Fraction(c[i].upper)) for i in range(3) for c in columns]
    values = []
    for picks in itertools.product((0, 1), repeat=9):
        m = [[entries[3 * i + j][picks[3 * i + j]] for j in range(3)] for i in range(3)]
        values.append(_det3(m))
    assert Fraction(det.lower) <= min(values) and max(values) <= Fraction(det.upper)
    assert Fraction(triple.lower) <= min(values) and max(values) <= Fraction(triple.upper)


def test_the_determinant_follows_its_law_for_small_matrices_and_refuses_what_is_not_square():
    assert Matrix([[Quantity(2.0), Quantity(0.0)], [Quantity(0.0), Quantity(3.0)]]).determinant() \
        .value == 6.0  # fmt: skip
    assert Matrix.identity(3).determinant().value == 1.0
    swapped = Matrix([[Quantity(0.0), Quantity(1.0)], [Quantity(1.0), Quantity(0.0)]])
    assert swapped.determinant().value == -1.0  # a swap of two rows changes the sign
    with pytest.raises(ValueError, match="A1.30"):
        Matrix([[Quantity(1.0), Quantity(2.0), Quantity(3.0)],
                [Quantity(4.0), Quantity(5.0), Quantity(6.0)]]).determinant()  # fmt: skip


def _exact(matrix):
    """The entries of a matrix as Fractions of their nominal binary64 values (no ranges here)."""
    return [[Fraction(entry.value) for entry in row] for row in matrix.rows]


def test_the_transpose_exchanges_rows_and_columns_and_the_adjoint_law_holds_on_exact_entries():
    m = Matrix([[Quantity(1.0), Quantity(2.0), Quantity(3.0)],
                [Quantity(4.0), Quantity(-5.0), Quantity(0.5)]])  # fmt: skip
    t = m.transpose()
    assert t.shape == (3, 2)
    assert [[entry.value for entry in row] for row in t.rows] == [[1.0, 4.0], [2.0, -5.0], [3.0, 0.5]]
    assert [[entry.value for entry in row] for row in t.transpose().rows] == [
        [entry.value for entry in row] for row in m.rows]  # fmt: skip
    v = Vector3(Quantity(0.25), Quantity(-2.0), Quantity(1.5))
    w = Vector2(Quantity(3.0), Quantity(-0.75))
    # (M v) · w = v · (Mᵀ w), each side an exact Fraction of the binary64 inputs
    lhs = sum(Fraction(w[i].value) * sum(Fraction(row[j].value) * Fraction(v[j].value)
                                         for j in range(3)) for i, row in enumerate(m.rows))
    rhs = sum(Fraction(v[j].value) * sum(Fraction(t.rows[j][i].value) * Fraction(w[i].value)
                                         for i in range(2)) for j in range(3))
    assert lhs == rhs
    left = m.apply(v).dot(w)
    right = v.dot(t.apply(w))
    assert Fraction(left.lower) <= lhs <= Fraction(left.upper)
    assert Fraction(right.lower) <= rhs <= Fraction(right.upper)


def test_the_product_of_two_matrices_is_exact_and_multiplies_the_determinants_and_the_action():
    m = Matrix([[Quantity(1.0), Quantity(2.0), Quantity(0.0)],
                [Quantity(0.5), Quantity(-1.0), Quantity(3.0)],
                [Quantity(2.0), Quantity(0.0), Quantity(1.0)]])  # fmt: skip
    n = Matrix([[Quantity(0.0), Quantity(1.0), Quantity(4.0)],
                [Quantity(2.0), Quantity(-3.0), Quantity(0.25)],
                [Quantity(1.0), Quantity(0.5), Quantity(-2.0)]])  # fmt: skip
    product = m.compose(n)
    assert product.shape == (3, 3)
    a, b = _exact(m), _exact(n)
    for i in range(3):
        for j in range(3):
            truth = sum(a[i][k] * b[k][j] for k in range(3))
            entry = product.rows[i][j]
            assert Fraction(entry.lower) <= truth <= Fraction(entry.upper)
    # det(M N) = det M · det N, and M (N v) = (M N) v, each an enclosure of one exact number
    det_truth = _det3(a) * _det3(b)
    det = product.determinant()
    assert Fraction(det.lower) <= det_truth <= Fraction(det.upper)
    v = Vector3(Quantity(1.0), Quantity(-0.5), Quantity(2.0))
    for x, y in zip(m.apply(n.apply(v)), product.apply(v)):
        assert agrees(x, y)
    with pytest.raises(ValueError, match="A1.29"):
        m.compose(Matrix([[Quantity(1.0), Quantity(2.0)]]))


def _least_eigenvalue_truth():
    """The exact least eigenvalue 2 - √2 of [[2, 1, 0], [1, 2, 1], [0, 1, 2]], to 80 digits."""
    from decimal import Decimal, getcontext

    getcontext().prec = 80
    return Fraction(2) - Fraction(Decimal(2).sqrt())


def _tridiagonal():
    """The symmetric matrix with 2 on the diagonal and 1 beside it, its entries exact."""
    return Matrix([[Quantity(2.0), Quantity(1.0), Quantity(0.0)],
                   [Quantity(1.0), Quantity(2.0), Quantity(1.0)],
                   [Quantity(0.0), Quantity(1.0), Quantity(2.0)]])  # fmt: skip


def test_a_shift_below_the_least_eigenvalue_is_a_proven_bound_and_one_above_it_is_refused():
    truth = _least_eigenvalue_truth()
    bound = _tridiagonal().least_eigenvalue_bound(Quantity(0.5))
    assert bound.value == 0.5 and Fraction(bound.value) < truth  # λ_min > σ, σ = 0.5
    # a range for σ: its upper end 0.51 is still below λ_min, so 0.51 is the bound
    wide = _tridiagonal().least_eigenvalue_bound(Quantity(0.5, METRE_FREE, 0.01))
    assert wide.value == pytest.approx(0.51, abs=1e-15) and Fraction(wide.value) < truth
    with pytest.raises(ValueError, match="A1.31"):
        _tridiagonal().least_eigenvalue_bound(Quantity(0.6))  # above λ_min ≈ 0.5858
    with pytest.raises(ValueError, match="A1.31"):
        _tridiagonal().least_eigenvalue_bound(Quantity(0.58, METRE_FREE, 0.01))  # range reaches it


def test_a_diagonal_matrix_has_its_least_entry_as_the_bound_and_a_non_symmetric_one_is_refused():
    diagonal = Matrix([[Quantity(1.0), Quantity(0.0)], [Quantity(0.0), Quantity(4.0)]])
    assert diagonal.least_eigenvalue_bound(Quantity(0.9)).value == 0.9  # λ_min = 1 > 0.9
    with pytest.raises(ValueError, match="A1.31"):
        diagonal.least_eigenvalue_bound(Quantity(1.0))  # a zero pivot: no proof of positivity
    skew = Matrix([[Quantity(2.0), Quantity(1.0)], [Quantity(1.5), Quantity(2.0)]])
    with pytest.raises(ValueError, match="A1.31"):
        skew.least_eigenvalue_bound(Quantity(0.5))  # M_01 = 1 and M_10 = 1.5 do not agree


INV_KG = Dimension(mass=-1)  # 1/kg: the kind of J M⁻¹ Jᵀ, the inverse mass of Tier 7's constraints


def _per_kilogram_matrix():
    """[[2, 1, 0], [1, 2, 1], [0, 1, 2]] per kilogram: the least eigenvalue is 2 - √2 per kilogram."""
    return Matrix([[Quantity(2.0, INV_KG), Quantity(1.0, INV_KG), Quantity(0.0, INV_KG)],
                   [Quantity(1.0, INV_KG), Quantity(2.0, INV_KG), Quantity(1.0, INV_KG)],
                   [Quantity(0.0, INV_KG), Quantity(1.0, INV_KG), Quantity(2.0, INV_KG)]])  # fmt: skip


def test_a_per_kilogram_matrix_has_a_proven_bound_on_its_least_eigenvalue_without_a_root():
    truth = _least_eigenvalue_truth()  # 2 - √2 to 80 digits, per kilogram
    bound = _per_kilogram_matrix().least_eigenvalue_bound(Quantity(0.5, INV_KG))
    assert bound.dimension == INV_KG and bound.value == 0.5
    assert Fraction(bound.value) < truth
    with pytest.raises(ValueError, match="A1.31"):
        _per_kilogram_matrix().least_eigenvalue_bound(Quantity(0.6, INV_KG))  # above 2 - √2


def test_the_ldl_pivots_multiply_to_the_exact_determinant_of_the_shifted_matrix():
    # B = A - σI = L D Lᵀ, so det B = d_0 d_1 d_2: the product of the pivots' ranges holds it
    sigma = Fraction(0.5)  # the binary64 value the engine receives
    lower, pivots = _per_kilogram_matrix().ldl_shifted(Quantity(0.5, INV_KG))
    for i in range(3):
        assert lower.rows[i][i].value == 1.0  # L is unit lower triangular
    assert pivots.dimension == INV_KG
    product = pivots[0] * pivots[1] * pivots[2]
    exact = _det3([[Fraction(2.0) - sigma, Fraction(1.0), 0],
                   [Fraction(1.0), Fraction(2.0) - sigma, Fraction(1.0)],
                   [0, Fraction(1.0), Fraction(2.0) - sigma]])  # fmt: skip
    assert Fraction(product.lower) <= exact <= Fraction(product.upper)


def test_the_determinant_range_is_within_rounding_of_the_exact_hull_over_the_box():
    # The determinant is linear in each entry, so over the box of the entries' ranges its extremes
    # lie at the corners: the exact hull is the least and greatest of 2**9 Fraction determinants.
    # On [[1, 2, 3], [4, 5, 6], [7, 8, 10]] with ranges of 0.1 the expansion is four times as wide.
    nominal = (1.0, 2.0, 3.0, 4.0, 5.0, 6.0, 7.0, 8.0, 10.0)
    flat = [Quantity(v, METRE, 0.1) for v in nominal]
    m = Matrix([flat[0:3], flat[3:6], flat[6:9]])
    ends = [(Fraction(e.lower), Fraction(e.upper)) for e in flat]
    values = []
    for picks in itertools.product((0, 1), repeat=9):
        cell = [[ends[3 * i + j][picks[3 * i + j]] for j in range(3)] for i in range(3)]
        values.append(_det3(cell))
    truth_low, truth_high = min(values), max(values)
    exact_width = truth_high - truth_low
    hull = m.determinant_hull()
    assert Fraction(hull.lower) <= truth_low and truth_high <= Fraction(hull.upper)
    assert hull.dimension == METRE**3
    assert Fraction(hull.upper) - Fraction(hull.lower) <= Fraction(101, 100) * exact_width
    expansion = m.determinant()
    assert Fraction(expansion.upper) - Fraction(expansion.lower) > 3 * exact_width  # the gain
