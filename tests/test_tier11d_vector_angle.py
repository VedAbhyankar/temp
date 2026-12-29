"""Tier 11d: the angle between two vectors is an enclosure of arccos(u.w / (|u| |w|)), in radians.

The function is mathematics.trigonometric.angle (the function table's `by` names it there, since
Tier 1's vector module may not import Tier 11d's arccos; B15b of the language spec, section 12.5).
"""

import math

import pytest

from mathematics.core.quantity import DIMENSIONLESS, METRE, SECOND, Quantity
from mathematics.special.trigonometric import angle
from mathematics.geometry.vector import Vector2, Vector3


def flat(x, y):
    return Vector2(Quantity(x), Quantity(y))


# acos's own enclosure at 0 is 4.9e-15 wide (its sine bracket's margins, Tier 11d); a rounded
# cosine adds a few ulps more, so the angle's enclosures are held to 2e-14
WIDTH = 2e-14


def encloses(q, exact):
    return q.lower <= exact <= q.upper


def test_perpendicular_vectors_enclose_a_right_angle():
    theta = angle(flat(1.0, 0.0), flat(0.0, 1.0))
    assert encloses(theta, math.pi / 2)
    assert theta.upper - theta.lower < WIDTH
    assert theta.dimension == DIMENSIONLESS


def test_parallel_vectors_enclose_zero():
    # the cosine's enclosure may reach past 1 by rounding: the cut to [-1, 1] keeps acos defined
    assert encloses(angle(flat(1.0, 0.0), flat(2.0, 0.0)), 0.0)
    assert encloses(angle(flat(1.0, 2.0), flat(3.0, 6.0)), 0.0)


def test_antiparallel_vectors_enclose_pi():
    # the cosine's enclosure may reach below -1 by rounding: the cut to [-1, 1] keeps acos defined
    theta = angle(flat(1.0, 0.0), flat(-3.0, 0.0))
    assert encloses(theta, math.pi)
    assert theta.upper <= math.pi + WIDTH


def test_three_dimensional_case_encloses_the_arccos_of_the_cosine():
    u = Vector3(Quantity(1.0), Quantity(2.0), Quantity(2.0))
    w = Vector3(Quantity(2.0), Quantity(0.0), Quantity(1.0))
    exact = math.acos(4.0 / (3.0 * math.sqrt(5.0)))
    theta = angle(u, w)
    assert encloses(theta, exact)
    assert theta.upper - theta.lower < WIDTH


def test_zero_vector_is_refused_because_the_angle_is_undefined():
    with pytest.raises(ValueError, match="zero"):
        angle(flat(0.0, 0.0), flat(1.0, 0.0))
    with pytest.raises(ValueError, match="zero"):
        angle(flat(1.0, 0.0), flat(0.0, 0.0))


def test_a_vector_whose_range_reaches_zero_is_refused():
    fuzzy = Vector2(Quantity.from_ends(0.0, -1e-9, 1e-9), Quantity(0.0))
    with pytest.raises(ValueError, match="zero"):
        angle(fuzzy, flat(1.0, 0.0))


def test_quantities_with_units_give_an_angle_in_radians():
    # a length vector and a time vector: the ratio is dimensionless, so the angle is too
    u = Vector2(Quantity(3.0, METRE), Quantity(4.0, METRE))
    w = Vector2(Quantity(1.0, SECOND), Quantity(0.0, SECOND))
    theta = angle(u, w)
    assert theta.dimension == DIMENSIONLESS
    assert encloses(theta, math.acos(3.0 / 5.0))


def test_units_do_not_change_the_angle():
    plain = angle(flat(3.0, 4.0), flat(1.0, 0.0))
    metric = angle(
        Vector2(Quantity(3.0, METRE), Quantity(4.0, METRE)),
        Vector2(Quantity(1.0, METRE), Quantity(0.0, METRE)),
    )
    assert metric.dimension == DIMENSIONLESS
    assert metric.lower <= plain.value <= metric.upper
    assert metric.value == pytest.approx(plain.value, abs=1e-15)
