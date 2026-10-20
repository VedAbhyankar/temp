"""Tier 1: the mathematics of directions, vectors and the angles that make them.

A walk 3 m east and 4 m north ends 5 m from where it began. Vectors add, subtract and
scale axis by axis, and a flat vector and a solid one never combine. A launch at 20 m/s
and 45 degrees is 14.142 m/s along and 14.142 m/s up, by sines and cosines with proven
ranges: sin 30 degrees holds one half. The dot and cross products entered with the tiers
that needed them; normalize and the angle between two vectors still wait.
"""

import copy
import math
import random
from decimal import Decimal, getcontext
from fractions import Fraction

import pytest

from engine.tier0_kinematics_scalar.quantity import (
    DIMENSIONLESS,
    METRE,
    METRE_PER_SECOND,
    SECOND,
    DimensionError,
    Quantity,
    decimal,
    quoted,
)
from engine.tier1_vectors.angles import PI, cos, degrees, polar, reduced, sin, spherical
from engine.tier1_vectors.metric import CHEBYSHEV, MANHATTAN
from engine.tier1_vectors.vector import AxisCountError, Vector, Vector2, Vector3, agrees

PI_50 = Fraction("3.14159265358979323846264338327950288419716939937510")


def m(*values):
    return Vector(*(value * METRE for value in values))


def holds(quantity, exact):
    return abs(Fraction(quantity.value) - exact) <= Fraction(quantity.radius)


def test_a_walk_3m_east_and_4m_north_ends_5m_away():
    walk = Vector2(3.0 * METRE, 4.0 * METRE)

    assert walk.axes == 2 and walk.dimension == METRE
    assert agrees(walk.magnitude(), 5.0 * METRE)
    assert walk.magnitude().radius == 0.0  # 9 + 16 = 25, and its root, are exact
    assert agrees(m(1, 2, 2).magnitude(), 3.0 * METRE)


def test_vectors_add_subtract_and_scale_axis_by_axis():
    assert agrees(m(1, 2) + m(3, 4), m(4, 6))
    assert agrees(m(1, 2) - m(3, 5), m(-2, -3))
    assert agrees(-m(1, -2), m(-1, 2))
    assert agrees(m(1, 2) * 2.0, m(2, 4)) and agrees(2.0 * m(1, 2), m(2, 4))
    velocity = Vector2(3.0 * METRE_PER_SECOND, -4.0 * METRE_PER_SECOND)
    displacement = velocity * (2.0 * SECOND)
    assert displacement.dimension == METRE and agrees(displacement, m(6, -8))
    assert agrees(displacement[1], -8.0 * METRE) and len(displacement) == 2


def test_a_position_cannot_be_added_to_a_velocity():
    with pytest.raises(DimensionError):
        m(1, 2) + Vector2(1.0 * METRE_PER_SECOND, 2.0 * METRE_PER_SECOND)


def test_a_vector_holds_one_kind_of_quantity():
    with pytest.raises(DimensionError):
        Vector(1.0 * METRE, 2.0 * SECOND)
    with pytest.raises(TypeError):
        Vector(1.0 * METRE, 2.0)
    with pytest.raises(ValueError):
        Vector()


def test_a_flat_vector_and_a_solid_one_cannot_be_combined():
    with pytest.raises(AxisCountError):
        m(1, 2) + m(1, 2, 3)
    with pytest.raises(AxisCountError):
        agrees(m(1, 2), m(1, 2, 0))


class Arrow(Vector):
    """A kind of vector of its own, as Tier 13b's spacetime vector is."""

    __slots__ = ()


def test_a_vectors_operations_keep_its_kind_and_two_kinds_never_combine():
    a = Arrow(1.0 * METRE, 2.0 * METRE)
    b = Arrow(0.5 * METRE, -1.0 * METRE)
    made = [
        a + b,
        a - b,
        -a,
        2.0 * a,
        a * 2.0,
        a.widened_by(b.axis_sizes()),
        a.nominal(),
        a.radii(),
    ]
    made.append(a.axis_sizes())
    assert all(type(vector) is Arrow for vector in made)
    assert type(copy.deepcopy(a)) is Arrow and repr(a).startswith("Arrow(")
    with pytest.raises(TypeError, match="kind"):
        a + m(1, 2)  # A1.1: a sum of two kinds of vector is no vector of either
    with pytest.raises(TypeError, match="kind"):
        m(1, 2) - a


@pytest.mark.parametrize("name", ["normalize", "angle_between"])
def test_a_vector_has_no_normalize_or_angle_yet(name):
    # Each enters with the tier whose scenario needs it, as the dot product did at Tier 3
    # and the cross product at Tier 6.
    with pytest.raises(AttributeError):
        getattr(m(1, 2), name)
    with pytest.raises(AttributeError):
        getattr(Vector3(1.0 * METRE, 2.0 * METRE, 3.0 * METRE), name)


def test_vectors_are_never_compared_with_equals_and_never_change():
    walk = m(3, 4)
    with pytest.raises(TypeError):
        _ = walk == m(3, 4)
    with pytest.raises(TypeError):
        bool(walk)
    with pytest.raises(AttributeError):
        walk.components = ()
    assert copy.deepcopy(walk) is walk


def test_a_length_holds_the_exact_length_of_five_hundred_vectors():
    rng = random.Random(1687)  # the Principia's year
    for _ in range(500):
        axes = rng.choice([2, 3])
        values = [rng.uniform(-1e3, 1e3) for _ in range(axes)]
        length = m(*values).magnitude()
        exact_square = sum(Fraction(value) ** 2 for value in values)
        low = max(Fraction(length.value) - Fraction(length.radius), Fraction(0))
        assert low**2 <= exact_square <= (Fraction(length.value) + Fraction(length.radius)) ** 2
        assert length.lower >= 0.0 or length.value - length.radius < 0.0


def test_an_uncertain_vector_keeps_every_corner_of_its_box_inside_its_length():
    box = Vector(Quantity(3.0, METRE, radius=0.1), Quantity(4.0, METRE, radius=0.2))
    length = box.magnitude()
    for dx in (-0.1, 0.1):
        for dy in (-0.2, 0.2):
            corner = (Fraction(3.0) + Fraction(dx)) ** 2 + (Fraction(4.0) + Fraction(dy)) ** 2
            assert (Fraction(length.value) - Fraction(length.radius)) ** 2 <= corner
            assert corner <= (Fraction(length.value) + Fraction(length.radius)) ** 2


def test_pi_lies_within_its_range():
    assert PI.dimension == DIMENSIONLESS
    assert holds(PI, PI_50) and PI.radius <= 2.0**-51


@pytest.mark.parametrize(
    "angle, sine, cosine",
    [
        ("0", "0", "1"),
        ("30", "0.5", None),
        ("60", None, "0.5"),
        ("90", "1", "0"),
        ("180", "0", "-1"),
    ],
)
def test_sines_and_cosines_of_the_textbook_angles_hold_their_exact_values(angle, sine, cosine):
    turn = degrees(decimal(angle, DIMENSIONLESS))
    if sine is not None:
        assert holds(sin(turn), Fraction(sine))
    if cosine is not None:
        assert holds(cos(turn), Fraction(cosine))


def _exact_sin_cos(x):
    """sin and cos of the rational x by their series, to 40 digits, in Decimal."""
    getcontext().prec = 60
    x = Decimal(x.numerator) / Decimal(x.denominator)
    s, c, term_s, term_c = Decimal(0), Decimal(0), x, Decimal(1)
    for k in range(80):
        s, c = s + term_s, c + term_c
        term_s = -term_s * x * x / ((2 * k + 2) * (2 * k + 3))
        term_c = -term_c * x * x / ((2 * k + 1) * (2 * k + 2))
    return Fraction(s), Fraction(c)


def test_sine_and_cosine_hold_their_exact_values_at_two_hundred_angles():
    rng = random.Random(1638)
    for _ in range(200):
        x = rng.uniform(-6.5, 6.5)
        exact_sin, exact_cos = _exact_sin_cos(Fraction(x))
        angle = Quantity(x)
        assert holds(sin(angle), exact_sin) and holds(cos(angle), exact_cos)
        # Summed without reducing the angle first, the series' largest term, about
        # e^|x|, sets the rounding left in the range: a few ulps of it, no more.
        assert max(sin(angle).radius, cos(angle).radius) <= 16 * math.ulp(math.exp(abs(x)))
        assert agrees(sin(angle) * sin(angle) + cos(angle) * cos(angle), Quantity(1.0))


def test_an_angle_must_be_a_plain_number_and_not_too_large():
    with pytest.raises(DimensionError):
        sin(2.0 * METRE)
    with pytest.raises(ValueError):
        cos(Quantity(100.0))


def test_an_oscillators_phase_of_10_rad_is_reduced_by_whole_turns_and_its_cosine_holds_its_exact_value():
    # cos 10t at t = 1 s, the phase of a 1 kg block on a 100 N/m spring: cos 10 =
    # -0.83907152907645245225886394782406483451993016513316854683595373104879...
    phase = reduced(Quantity(10.0))  # two whole turns: 10 - 4 pi = -2.566370614359172...
    # 4π's ends lie on its grid, 2**-49 apart: π's ends one step either side, scaled by 4, and one
    # step more from the radius rounded upward; the subtraction from 10 is exact (F12b, A0.8)
    assert abs(phase.value - (10.0 - 4 * math.pi)) < 1e-15
    assert phase.radius <= 2 * math.ulp(4 * math.pi)
    found = cos(phase)
    assert found.lower <= -0.8390715290764524 <= found.upper and found.radius < 1e-14
    found = sin(reduced(Quantity(1000.0)))  # 159 turns; sin 1000 = 0.826879540532002...
    assert found.lower <= 0.8268795405320025 <= found.upper and found.radius < 1e-12


def test_20m_per_s_at_45_degrees_is_14_142m_per_s_along_and_up():
    launch = polar(decimal("20", METRE_PER_SECOND), degrees(decimal("45", DIMENSIONLESS)))

    assert launch.axes == 2 and launch.dimension == METRE_PER_SECOND
    assert agrees(launch[0], quoted("14.142136", METRE_PER_SECOND))
    assert agrees(launch[0], launch[1])
    assert agrees(launch.magnitude(), 20.0 * METRE_PER_SECOND)


def test_a_kick_at_30_degrees_up_and_90_degrees_round_is_along_the_third_axis():
    # y is up; azimuth turns from the x axis toward the z axis.
    kick = spherical(
        decimal("20", METRE_PER_SECOND),
        degrees(decimal("30", DIMENSIONLESS)),
        degrees(decimal("90", DIMENSIONLESS)),
    )

    assert kick.axes == 3
    assert agrees(kick[0], 0.0 * METRE_PER_SECOND)
    assert agrees(kick[1], 10.0 * METRE_PER_SECOND)
    assert agrees(kick[2], quoted("17.320508", METRE_PER_SECOND))
    assert agrees(kick.magnitude(), 20.0 * METRE_PER_SECOND)


def test_the_cross_product_of_two_flat_vectors_is_their_signed_area():
    # Re-opened at Tier 6 for the torque r x F. In a plane it is one number, positive when
    # b lies counterclockwise of a, its range holding the exact answer.
    east, north = m(3, 0), m(0, 4)
    assert east.cross(north).value == 12.0 and east.cross(north).radius == 0.0
    assert north.cross(east).value == -12.0  # the other way round, the other sign
    assert m(2, 1).cross(m(4, 2)).value == 0.0  # parallel: no area
    force = Vector(0.0 * SECOND, 5.0 * SECOND)
    assert m(2, 0).cross(force).dimension == METRE * SECOND
    with pytest.raises(AxisCountError):
        m(1, 2).cross(m(1, 2, 3))
    with pytest.raises(TypeError):
        m(1, 2).cross(1.0 * METRE)
    rng = random.Random(6)
    for _ in range(300):
        a = [rng.uniform(-1e3, 1e3) for _ in range(2)]
        b = [rng.uniform(-1e3, 1e3) for _ in range(2)]
        ra = [abs(x) * 1e-9 * rng.random() for x in a]
        u = Vector(*(Quantity(x, METRE, r) for x, r in zip(a, ra)))
        w = Vector(*(Quantity(x, SECOND) for x in b))
        exact = Fraction(a[0]) * Fraction(b[1]) - Fraction(a[1]) * Fraction(b[0])
        widest = Fraction(ra[0]) * abs(Fraction(b[1])) + Fraction(ra[1]) * abs(Fraction(b[0]))
        product = u.cross(w)
        assert product.dimension == METRE * SECOND
        assert holds(product, exact) and Fraction(product.radius) >= widest


def test_the_cross_product_in_space_is_the_vector_at_right_angles_to_both():
    # Re-opened at Tier 11a for the Lorentz force q v x B: x cross y is z, the right-hand
    # rule, and the product lies at right angles to both factors, its size their area.
    x, y, z = m(1, 0, 0), m(0, 1, 0), m(0, 0, 1)

    def area(*values):
        return Vector(*(value * (METRE * METRE) for value in values))

    assert agrees(x.cross(y), area(0, 0, 1)) and agrees(y.cross(z), area(1, 0, 0))
    assert agrees(z.cross(x), area(0, 1, 0)) and agrees(y.cross(x), area(0, 0, -1))
    a, b = m(2, 3, 4), m(-1, 5, 2)
    product = a.cross(b)
    assert agrees(product, area(-14, -8, 13)) and product.dimension == METRE * METRE
    assert agrees(product.dot(a), 0.0 * METRE**3) and agrees(product.dot(b), 0.0 * METRE**3)
    flat = m(2, 3).cross(m(-1, 5))  # the flat product is the z component of the one in space
    assert flat.value == m(2, 3, 0).cross(m(-1, 5, 0))[2].value
    rng = random.Random(11)
    for _ in range(200):
        u = [Fraction(rng.uniform(-1e3, 1e3)) for _ in range(3)]
        w = [Fraction(rng.uniform(-1e3, 1e3)) for _ in range(3)]
        found = m(*map(float, u)).cross(m(*map(float, w)))
        exact = (u[1] * w[2] - u[2] * w[1], u[2] * w[0] - u[0] * w[2], u[0] * w[1] - u[1] * w[0])
        assert all(holds(c, e) for c, e in zip(found, exact))


def test_the_dot_product_of_two_vectors_sums_their_products_axis_by_axis():
    # Re-opened at Tier 3 for the work F . d. Its range holds the exact answer, and a
    # vector dotted with itself gives the square of its length.
    across, along = m(0, 3), m(4, 0)
    assert across.dot(along).value == 0.0 and across.dot(along).radius == 0.0
    assert agrees(m(1, 2, 2).dot(m(1, 2, 2)), 9.0 * METRE * METRE)
    velocity = Vector(1.0 * METRE_PER_SECOND, 2.0 * METRE_PER_SECOND)
    assert m(3, 4).dot(velocity).dimension == METRE * METRE_PER_SECOND
    with pytest.raises(AxisCountError):
        m(1, 2).dot(m(1, 2, 3))
    with pytest.raises(TypeError):
        m(1, 2).dot(1.0 * METRE)
    rng = random.Random(3)
    for _ in range(300):
        axes = rng.choice((2, 3))
        a = [rng.uniform(-1e3, 1e3) for _ in range(axes)]
        b = [rng.uniform(-1e3, 1e3) for _ in range(axes)]
        ra = [abs(x) * 1e-9 * rng.random() for x in a]
        u = Vector(*(Quantity(x, METRE, r) for x, r in zip(a, ra)))
        w = Vector(*(Quantity(x, SECOND) for x in b))
        exact = sum(Fraction(x) * Fraction(y) for x, y in zip(a, b))
        widest = sum(Fraction(r) * abs(Fraction(y)) for r, y in zip(ra, b))
        product = u.dot(w)
        assert product.dimension == METRE * SECOND
        assert holds(product, exact) and Fraction(product.radius) >= widest


def test_the_metric_of_space_is_a_choice_and_the_same_walk_has_three_lengths():
    # Re-opened for the user's environment: the metric is chosen per scene. The walk is
    # 5 m by Pythagoras, 7 m by the taxicab and 4 m by the chessboard king.
    from engine.tier0_kinematics_scalar.quantity import IndeterminateError
    from engine.tier1_vectors import metric

    walk = m(3, 4)
    assert agrees(metric.EUCLIDEAN.length(walk), 5.0 * METRE)
    assert agrees(metric.MANHATTAN.length(walk), 7.0 * METRE)
    assert agrees(metric.CHEBYSHEV.length(walk), 4.0 * METRE)
    assert agrees(metric.MANHATTAN.distance(m(1, 1), m(-2, 5)), 7.0 * METRE)
    direction = metric.MANHATTAN.direction(walk)  # length one by its own metric
    assert agrees(metric.MANHATTAN.length(direction), Quantity(1.0))
    tie = Vector(Quantity(2.0, METRE, 0.1), Quantity(2.0, METRE, 0.1))
    assert metric.CHEBYSHEV.length(tie).upper >= 2.1  # undecided largest: the range holds both
    assert set(metric.METRICS) == {"euclidean", "manhattan", "chebyshev"}
    with pytest.raises(TypeError):
        metric.EUCLIDEAN.length(3.0 * METRE)
    assert IndeterminateError


def test_map_replaces_each_component_and_returns_the_same_kind_of_vector():
    # Re-opened for Tier 5's stand-ins (re-opening 11): each component is replaced by a function
    # of it, and the results must share one dimension, as the constructor requires.
    g = m(0, 9.8)
    doubled = g.map(lambda c: c * 2.0)
    assert [c.value for c in doubled] == [0.0, 19.6] and doubled.dimension == METRE
    stand_ins = {id(g[1]): Quantity(9.81, METRE, 0.01)}
    swapped = g.map(lambda c: stand_ins.get(id(c), c))
    assert swapped[0] is g[0] and swapped[1] is stand_ins[id(g[1])]

    class Kind(Vector):
        """A kind of vector a later tier defines (re-opening 5)."""

    assert type(Kind(1.0 * METRE, 2.0 * METRE).map(lambda c: c)) is Kind
    with pytest.raises(DimensionError):
        m(1, 2).map(lambda c: c if c.value < 1.5 else Quantity(c.value, SECOND))
    with pytest.raises(TypeError):
        m(1, 2).map(lambda c: c.value)


def test_dot_and_cross_keep_the_kinds_apart_a11():
    # Re-opened for the rigour sweep (Sprint 7, A1.1): dot and cross refuse mixed kinds
    # and return the operands' kind (re-opening 5).
    arrow_2d_1 = Arrow(1.0 * METRE, 2.0 * METRE)
    arrow_2d_2 = Arrow(3.0 * METRE, 4.0 * METRE)
    vector_2d = m(3, 4)

    # Dot product of subclass with plain Vector raises TypeError with "kind"
    with pytest.raises(TypeError, match="kind"):
        arrow_2d_1.dot(vector_2d)
    with pytest.raises(TypeError, match="kind"):
        vector_2d.dot(arrow_2d_1)

    # Cross product (flat) of subclass with plain Vector raises TypeError with "kind"
    with pytest.raises(TypeError, match="kind"):
        arrow_2d_1.cross(vector_2d)
    with pytest.raises(TypeError, match="kind"):
        vector_2d.cross(arrow_2d_1)

    # Cross product in space of subclass with plain Vector raises TypeError with "kind"
    arrow_3d = Arrow(1.0 * METRE, 2.0 * METRE, 3.0 * METRE)
    vector_3d = Vector3(1.0 * METRE, 2.0 * METRE, 3.0 * METRE)
    with pytest.raises(TypeError, match="kind"):
        arrow_3d.cross(vector_3d)
    with pytest.raises(TypeError, match="kind"):
        vector_3d.cross(arrow_3d)

    # Two subclass vectors crossed return the subclass
    result_2d = arrow_2d_1.cross(arrow_2d_2)
    assert isinstance(result_2d, Quantity)  # flat cross product is a scalar

    result_3d = Arrow(1.0 * METRE, 0.0 * METRE, 0.0 * METRE).cross(
        Arrow(0.0 * METRE, 1.0 * METRE, 0.0 * METRE)
    )
    assert type(result_3d) is Arrow


def test_the_length_of_a_vector_with_a_wide_component_keeps_its_lower_end_above_zero():
    """Rigour sweep, audit D1: the square of (2 +- 1) m is [1, 9] m^2, not [-1, 9] cut at zero.

    |x| lies in [1, 3] for x in [1, 3], and t -> t^2 rises on t >= 0 (audit section 4.5), so the
    length of (2 +- 1, 0) m lies in [1, 3] m: its lower end is 1 m, less the rounding of the root.
    """
    v = Vector2(Quantity(2.0, METRE, 1.0), Quantity(0.0, METRE))
    length = v.magnitude()
    assert 0.999 <= length.lower <= 1.0
    assert 3.0 <= length.upper <= 3.001


def test_a_length_by_any_metric_is_never_below_zero():
    """Rigour sweep, audit G3: a sum of sizes and a largest size are at least zero.

    The Manhattan length of (0 +- 1, 0 +- 1) m is [0, 2] m. The Chebyshev length is the largest
    size, [0, 1] m, whose first-order radius reached about 5.6e-16 m below zero on main.
    """
    v = Vector2(Quantity(0.0, METRE, 1.0), Quantity(0.0, METRE, 1.0))
    assert MANHATTAN.length(v).lower == 0.0
    assert CHEBYSHEV.length(v).lower == 0.0
    assert MANHATTAN.length(v).upper >= 2.0
    assert CHEBYSHEV.length(v).upper >= 1.0


def test_a_length_above_zero_is_left_as_it_is_by_the_cut():
    w = Vector2(Quantity(3.0, METRE, 0.01), Quantity(4.0, METRE, 0.01))
    for metric in (MANHATTAN, CHEBYSHEV):
        length = metric.length(w)
        assert length.lower > 0.0
        assert length.lower >= 2.9 and length.upper <= 7.03


def test_a_unit_vectors_components_lie_within_minus_one_and_one_by_every_metric():
    """Rigour sweep, audit G2: |u_i| <= |u| for each norm, so a component of a unit vector is in
    [-1, 1]. On main the direction of (1 +- 0.1, 0) m had its x-part reach 1.392 by Euclid's
    norm and 1.222 by the Manhattan and Chebyshev norms (section 4.4)."""
    from engine.tier1_vectors.metric import EUCLIDEAN

    v = Vector2(Quantity(1.0, METRE, 0.1), Quantity(0.0, METRE))
    for metric in (EUCLIDEAN, MANHATTAN, CHEBYSHEV):
        for part in metric.direction(v).components:
            assert -1.0 <= part.lower and part.upper <= 1.0


def test_a_unit_vectors_part_that_misses_minus_one_to_one_is_refused():
    """A range which misses [-1, 1] altogether is a bug in the enclosure, and is refused (A1.3)."""
    from engine.tier1_vectors.metric import _within_unit

    with pytest.raises(ValueError, match="A1.3"):
        _within_unit(Quantity(2.0, DIMENSIONLESS, 0.5))


def test_the_square_of_a_lopsided_range_is_the_squares_of_its_ends():
    """Rigour review of sprints 1 and 4: x in [0.5, 3] m, nominal 1 m, has x^2 in [0.25, 9] m^2.

    Read from the radius (2 m, the larger side) the square reached 0, and the direction of
    (0 +- 0.1, [0.5, 3]) m, surely away from zero, was refused under A1.28.
    """
    from engine.tier1_vectors.metric import EUCLIDEAN

    lopsided = Quantity.from_ends(1.0, 0.5, 3.0, METRE)
    length = Vector2(Quantity(0.0, METRE), lopsided).magnitude()
    assert 0.4999 <= length.lower <= 0.5 and 3.0 <= length.upper <= 3.0001
    u = EUCLIDEAN.direction(Vector2(Quantity(0.0, METRE, 0.1), lopsided))
    assert u[1].lower > 0.98 and u[1].upper == 1.0


def test_the_euclidean_direction_is_its_exact_hull_and_a_vector_near_zero_has_none():
    """Rigour sweep, audit G2: u_i = v_i / sqrt(v_i^2 + s) over the box of the ranges (section
    4.4). (1 +- 0.1, 0) m points along x to within 1e-15; (3 +- 0.01, 4 +- 0.01) m holds
    (0.6, 0.8), each part narrower than 0.005 (the exact hull: 0.0045 in x, 0.0034 in y)."""
    from engine.tier0_kinematics_scalar.quantity import IndeterminateError
    from engine.tier1_vectors.metric import EUCLIDEAN

    along = EUCLIDEAN.direction(Vector2(Quantity(1.0, METRE, 0.1), Quantity(0.0, METRE)))
    assert abs(along[0].lower - 1.0) < 1e-15 and along[0].upper == 1.0
    assert along[1].lower <= 0.0 <= along[1].upper

    u = EUCLIDEAN.direction(Vector2(Quantity(3.0, METRE, 0.01), Quantity(4.0, METRE, 0.01)))
    assert u[0].lower <= 0.6 <= u[0].upper and u[1].lower <= 0.8 <= u[1].upper
    assert u[0].upper - u[0].lower < 0.005 and u[1].upper - u[1].lower < 0.005
    assert u[0].upper - u[0].lower > 0.0044 and u[1].upper - u[1].lower > 0.0033

    # a negative part: (-3, 4) mirrors (3, 4) in x
    m = EUCLIDEAN.direction(Vector2(Quantity(-3.0, METRE, 0.01), Quantity(4.0, METRE, 0.01)))
    assert m[0].lower <= -0.6 <= m[0].upper and m[1].lower <= 0.8 <= m[1].upper
    assert m[0].upper - m[0].lower < 0.005

    # the box holds the zero vector: the direction is refused (A1.28)
    with pytest.raises(IndeterminateError, match="A1.28"):
        EUCLIDEAN.direction(Vector2(Quantity(0.0, METRE, 0.1), Quantity(0.0, METRE, 0.1)))
    # a single axis: +-1
    one = EUCLIDEAN.direction(Vector(Quantity(2.0, METRE, 0.1)))
    assert one[0].lower <= 1.0 <= one[0].upper and one[0].upper == 1.0


def test_the_sine_of_an_interval_holds_its_true_range_on_its_monotone_pieces():
    # over [1.0135, 1.7948] the maximum π/2 lies inside, so the range is [sin 1.0135, 1] exactly; the radius widening
    # gave [0.5955, 1.3768] on main, a top beyond what sin can reach
    angle = Quantity.from_ends(1.40415, 1.0135, 1.7948)
    s = sin(angle)
    assert s.upper == 1.0
    assert s.lower <= math.sin(1.0135) and s.lower >= math.sin(1.0135) - 1e-14


def test_the_sine_of_random_intervals_holds_every_sampled_value_and_takes_its_extremes_on_the_pieces():
    rng = random.Random(1701)
    tolerance = 1e-15  # math.sin's rounding, a few binary64 steps at most
    for _ in range(200):
        value = rng.uniform(-7.0, 7.0)
        radius = rng.uniform(0.0, min(1.5, 8.0 - abs(value)))
        angle = Quantity(value, DIMENSIONLESS, radius)
        s = sin(angle)
        width = angle.upper - angle.lower
        samples = [math.sin(angle.lower + width * t / 2000) for t in range(2001)]
        assert -1.0 <= s.lower <= min(samples) + tolerance
        assert max(samples) - tolerance <= s.upper <= 1.0
        has_max = any(angle.lower <= math.pi * (2 * k + 0.5) <= angle.upper for k in range(-3, 3))
        has_min = any(angle.lower <= math.pi * (2 * k - 0.5) <= angle.upper for k in range(-3, 3))
        assert (s.upper == 1.0) == has_max
        assert (s.lower == -1.0) == has_min
        if not has_max:  # tight on the monotone pieces: the end values, within the sampling's error
            assert s.upper - max(samples) <= 1e-5
        if not has_min:
            assert min(samples) - s.lower <= 1e-5
