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
)
from engine.tier1_vectors.handedness import reflect
from engine.tier1_vectors.matrix import Matrix
from engine.tier1_vectors.vector import AxisCountError, Vector2, Vector3

FORCE = Dimension(length=1, time=-2, mass=1)  # kg m/s², a newton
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
