"""Tier 1, re-opening 9: a path prescribed as r(t), its acceleration split along the
tangent and the normal and about a pole, and v and a from sampled places.

The trigger: a body on a circle at a steady 6 m/s has an acceleration of 18 m/s², and
Tier 1's constant given acceleration cannot follow one that turns with the body.
"""

from fractions import Fraction

import pytest

from engine.tier0_kinematics_scalar.quantity import (
    METRE,
    METRE_PER_SECOND,
    METRE_PER_SECOND_SQUARED,
    SECOND,
    IndeterminateError,
    Quantity,
    agrees,
    decimal,
)
from engine.tier1_vectors import curvilinear as path
from engine.tier1_vectors.angles import PI, degrees, polar, sin
from engine.tier1_vectors.vector import AxisCountError, Vector, Vector2, Vector3
from engine.tier1_vectors.vector import agrees as vectors_agree

PS, PS2 = SECOND**-1, SECOND**-2
ORIGIN = Vector2(0.0 * METRE, 0.0 * METRE)
ZERO = Quantity(0.0, METRE_PER_SECOND_SQUARED)
MOMENTS = [decimal(t, SECOND) for t in ("0", "0.37", "1.3", "2.9", "7.25")]


def test_a_steady_circle_needs_an_acceleration_that_turns_with_the_body():
    ring = path.circle(ORIGIN, decimal("2", METRE), Quantity(0.0), decimal("3", PS))
    start, later = ring.state(0.0 * SECOND), ring.state(decimal("0.5", SECOND))
    assert agrees(start.a.magnitude(), decimal("18", METRE_PER_SECOND_SQUARED))
    assert not vectors_agree(start.a, later.a)  # one size, another direction


def test_uniform_circular_motion_is_v_squared_over_r_from_the_general_split():
    for radius, rate in (("2", "3"), ("0.35", "40"), ("384400000", "2.6617e-6")):
        R, w = decimal(radius, METRE), decimal(rate, PS)
        ring = path.circle(ORIGIN, R, Quantity(0.4), w)
        for t in MOMENTS:
            split = path.intrinsic(ring.state(t))
            assert agrees(split.tangential, ZERO)
            assert agrees(split.normal, split.speed * split.speed / R)  # v²/r
            assert agrees(split.normal, R * w * w)  # ω² r
            assert agrees(split.radius, R)
            assert vectors_agree(split.centre, ORIGIN)


def test_the_two_parts_add_back_to_the_acceleration_and_t_and_n_are_a_right_angled_pair():
    paths = (
        path.circle(ORIGIN, decimal("50", METRE), Quantity(0.0), decimal("0.2", PS),
                    decimal("0.05", PS2)),  # fmt: skip
        path.cycloid(ORIGIN, decimal("0.35", METRE), decimal("20", PS)),
        path.sine(ORIGIN, decimal("15", METRE_PER_SECOND), decimal("20", METRE),
                  Quantity(0.0314159, METRE**-1)),  # fmt: skip
    )
    one = Quantity(1.0)
    for each in paths:
        for t in MOMENTS[1:]:
            state = each.state(t)
            split = path.intrinsic(state)
            assert vectors_agree(split.along + split.across, state.a)
            assert agrees(split.tangent.dot(split.tangent), one)
            if split.unit_normal is not None:
                assert agrees(split.unit_normal.dot(split.unit_normal), one)
                assert agrees(split.tangent.dot(split.unit_normal), Quantity(0.0))


def test_a_wheel_spun_up_has_a_tangential_part_r_alpha_and_a_normal_part_r_omega_squared():
    R, alpha = decimal("0.3", METRE), decimal("4", PS2)
    wheel = path.circle(ORIGIN, R, Quantity(0.0), 0.0 * PS, alpha)
    for t in MOMENTS[1:]:
        split = path.intrinsic(wheel.state(t))
        w = alpha * t
        assert agrees(split.tangential, R * alpha)
        assert agrees(split.normal, R * w * w)


def test_the_projectiles_normal_part_is_g_cos_theta_and_its_apex_radius_is_vx_squared_over_g():
    g = decimal("9.8", METRE_PER_SECOND_SQUARED)
    v0 = polar(decimal("20", METRE_PER_SECOND), degrees(decimal("45", Quantity(0.0).dimension)))
    throw = path.constant_acceleration(ORIGIN, v0, Vector2(ZERO, -g))
    for t in MOMENTS[:4]:
        state = throw.state(t)
        split = path.intrinsic(state)
        cos_theta = state.v[0] / split.speed  # the velocity's angle above the level
        assert agrees(split.normal, g * cos_theta)
        assert agrees(split.tangential, -g * state.v[1] / split.speed)  # -g sin θ
    apex = v0[1] / g
    split = path.intrinsic(throw.state(apex))
    assert agrees(split.radius, v0[0] * v0[0] / g)  # 20.408 m
    assert agrees(split.tangential, ZERO)


def test_a_point_on_a_rolling_wheel_stops_at_the_ground_and_t_is_refused_there():
    R, w = decimal("0.35", METRE), decimal("20", PS)
    rim = path.cycloid(ORIGIN, R, w)
    cusp = 2.0 * PI / w
    with pytest.raises(IndeterminateError, match="A1.21"):
        path.intrinsic(rim.state(cusp))
    state = rim.state(cusp)
    assert agrees(state.a.magnitude(), R * w * w)  # 140 m/s², straight up at the cusp
    for t in (decimal("0.1", SECOND), decimal("0.25", SECOND)):  # ρ = 4R |sin(ωt/2)|
        split = path.intrinsic(rim.state(t))
        assert agrees(split.radius, 4.0 * R * abs(sin(0.5 * w * t)))
        assert agrees(split.speed, 2.0 * R * w * abs(sin(0.5 * w * t)))


def test_an_s_bend_changes_the_sign_of_its_curvature_and_n_is_refused_where_it_is_straight():
    road = path.sine(ORIGIN, decimal("15", METRE_PER_SECOND), decimal("20", METRE),
                     PI / decimal("100", METRE))  # fmt: skip
    left = path.intrinsic(road.state(decimal("10", SECOND)))  # x = 150 m, the second half-wave
    right = path.intrinsic(road.state(decimal("3", SECOND)))  # x = 45 m, the first
    assert right.signed.upper < 0.0 < left.signed.lower
    middle = path.intrinsic(road.state(decimal("100", METRE) / decimal("15", METRE_PER_SECOND)))
    assert middle.unit_normal is None and middle.radius is None  # A1.22
    assert agrees(middle.curvature, Quantity(0.0, METRE**-1))


def test_the_polar_split_of_a_circle_is_minus_r_theta_dot_squared_and_r_theta_double_dot():
    R, w, alpha = decimal("50", METRE), decimal("0.2", PS), decimal("0.05", PS2)
    track = path.circle(ORIGIN, R, Quantity(0.0), w, alpha)
    for t in MOMENTS:
        split = path.polar_split(track.state(t), ORIGIN)
        rate = w + alpha * t
        assert agrees(split.radial, -(R * rate * rate))
        assert agrees(split.transverse, R * alpha)
        assert agrees(split.r_rate, Quantity(0.0, METRE_PER_SECOND))


def _width(q):
    """The exact width of a range, as a Fraction of its binary64 ends."""
    return Fraction(q.upper) - Fraction(q.lower)


def test_the_direct_polar_forms_are_no_wider_on_the_circle_of_g1():
    # Audit G1: R = 2 ± 0.001 m, θ0 = 0.3, ω = 1.5 ± 0.001 rad/s, α = 0.2 rad/s², t = 0.7 s.
    # Exact over the box: a_r = -R (ω + α t)² and a_θ = R α, monotone in R and ω, so the four
    # corners hold the extremes. Every reference is a Fraction of the binary64 inputs.
    alpha, t = 0.2, 0.7
    track = path.circle(ORIGIN, Quantity(2.0, METRE, 0.001), Quantity(0.3),
                        Quantity(1.5, PS, 0.001), Quantity(alpha, PS2))  # fmt: skip
    state = track.state(Quantity(t, SECOND))
    split = path.polar_split(state, ORIGIN)
    corners = [(Fraction(2.0) + s * Fraction(0.001), Fraction(1.5) + u * Fraction(0.001))
               for s in (-1, 1) for u in (-1, 1)]  # fmt: skip
    radial = [-(R * (w + Fraction(alpha) * Fraction(t)) ** 2) for R, w in corners]
    transverse = [R * Fraction(alpha) for R, _ in corners]
    assert Fraction(split.radial.lower) <= min(radial)
    assert max(radial) <= Fraction(split.radial.upper)
    assert Fraction(split.transverse.lower) <= min(transverse)
    assert max(transverse) <= Fraction(split.transverse.upper)
    d = state.r - ORIGIN
    direct_radial = d.dot(state.a) / split.r  # (d · a)/r, A1.23's direct form
    direct_transverse = d.cross(state.a) / split.r  # (d × a)/r
    assert _width(split.radial) <= Fraction(101, 100) * _width(direct_radial)
    assert _width(split.transverse) <= Fraction(101, 100) * _width(direct_transverse)


def test_a_straight_line_has_no_polar_acceleration_though_each_term_is_not_zero():
    line = path.constant_acceleration(
        Vector2(decimal("-30", METRE), decimal("10", METRE)),
        Vector2(decimal("6", METRE_PER_SECOND), 0.0 * METRE_PER_SECOND),
        Vector2(ZERO, ZERO),
    )
    split = path.polar_split(line.state(decimal("3", SECOND)), ORIGIN)
    assert split.r_accel.lower > 0.0 and split.theta_accel.upper < 0.0
    assert agrees(split.radial, ZERO) and agrees(split.transverse, ZERO)


def test_the_polar_split_is_refused_in_space_and_at_the_pole():
    still = Vector3(ZERO, ZERO, ZERO)
    flight = path.constant_acceleration(Vector3(METRE * 1.0, METRE * 0.0, METRE * 0.0),
                                        Vector3(*(METRE_PER_SECOND * 1.0 for _ in range(3))),
                                        still)  # fmt: skip
    with pytest.raises(AxisCountError, match="A1.23"):
        path.polar_split(flight.state(0.0 * SECOND), Vector3(*(0.0 * METRE for _ in range(3))))
    ring = path.circle(ORIGIN, decimal("2", METRE), Quantity(0.0), decimal("3", PS))
    with pytest.raises(IndeterminateError, match="A1.23"):
        path.polar_split(ring.state(0.0 * SECOND), Vector2(decimal("2", METRE), 0.0 * METRE))


def test_a_path_refuses_vectors_of_the_wrong_kind():
    broken = path.Path("broken", {}, lambda t: ORIGIN, lambda t: ORIGIN, lambda t: ORIGIN,
                       lambda order, a, b: None)  # fmt: skip
    with pytest.raises(TypeError, match="A1.20"):
        broken.state(0.0 * SECOND)


def test_central_differences_hold_the_exact_velocity_and_acceleration_within_their_ranges():
    ring = path.circle(ORIGIN, decimal("2", METRE), Quantity(0.4), decimal("3", PS),
                       decimal("0.5", PS2))  # fmt: skip
    t = decimal("1.3", SECOND)
    exact = ring.state(t)
    for spacing in ("0.1", "0.01", "0.001", "1e-5"):
        h = decimal(spacing, SECOND)
        before, at, after = (ring.position(t + k * h) for k in (-1.0, 0.0, 1.0))
        v = path.sampled_velocity(before, after, h, ring.bound(3, t - h, t + h))
        a = path.sampled_acceleration(before, at, after, h, ring.bound(4, t - h, t + h))
        assert vectors_agree(v, exact.v) and vectors_agree(a, exact.a)


def test_derivative_bounds_with_signed_lengths_hold_for_negative_radius_and_amplitude():
    # Regression test for defect D2: the circle's, cycloid's and sine road's third and fourth
    # derivative bounds must take the absolute value of a signed radius or amplitude (A1.24).
    t = decimal("1", SECOND)
    h = decimal("0.01", SECOND)

    # Test circle with negative radius (still a valid path, just mirrored)
    ring_neg = path.circle(ORIGIN, decimal("-2", METRE), Quantity(0.0), decimal("3", PS))
    exact_neg = ring_neg.state(t)
    before_neg, after_neg = ring_neg.position(t - h), ring_neg.position(t + h)
    v_neg = path.sampled_velocity(before_neg, after_neg, h, ring_neg.bound(3, t - h, t + h))
    assert vectors_agree(v_neg, exact_neg.v)

    # Test sine road with negative amplitude (mirrored about the x-axis)
    road_neg = path.sine(ORIGIN, decimal("15", METRE_PER_SECOND), decimal("-0.5", METRE),
                         Quantity(0.0314159, METRE**-1))  # fmt: skip
    exact_road_neg = road_neg.state(t)
    before_road_neg, after_road_neg = road_neg.position(t - h), road_neg.position(t + h)
    v_road_neg = path.sampled_velocity(before_road_neg, after_road_neg, h,
                                       road_neg.bound(3, t - h, t + h))  # fmt: skip
    assert vectors_agree(v_road_neg, exact_road_neg.v)

    # Every third and fourth derivative bound of a mirrored path is a size: never below zero.
    wheel_neg = path.cycloid(ORIGIN, decimal("-0.3", METRE), decimal("2", PS))
    for mirrored in (ring_neg, road_neg, wheel_neg):
        for order in (3, 4):
            assert mirrored.bound(order, t - h, t + h).lower >= 0.0


def test_the_truncation_is_needed_and_the_range_is_narrowest_at_a_middle_spacing():
    ring = path.circle(ORIGIN, decimal("2", METRE), Quantity(0.4), decimal("3", PS))
    t = decimal("1.3", SECOND)
    exact = ring.state(t)
    h = decimal("0.01", SECOND)
    before, after = ring.position(t - h), ring.position(t + h)
    bare = path.sampled_velocity(before, after, h, Quantity(0.0, METRE / SECOND**3))
    assert not vectors_agree(bare, exact.v)  # the difference alone misses by ~ M₃h²/6
    widths = {}
    for spacing in ("0.1", "1e-3", "1e-5", "1e-7", "1e-9"):
        h = decimal(spacing, SECOND)
        v = path.sampled_velocity(ring.position(t - h), ring.position(t + h), h,
                                  ring.bound(3, t - h, t + h))  # fmt: skip
        widths[spacing] = v[0].radius
    assert widths["1e-5"] < widths["0.1"] and widths["1e-5"] < widths["1e-9"]


def test_a_flight_in_three_axes_splits_with_its_curvature_unsigned():
    v0 = Vector3(decimal("3", METRE_PER_SECOND), 0.0 * METRE_PER_SECOND, decimal("4", METRE_PER_SECOND))
    a0 = Vector3(ZERO, decimal("-2", METRE_PER_SECOND_SQUARED), ZERO)
    flight = path.constant_acceleration(Vector3(*(0.0 * METRE for _ in range(3))), v0, a0)
    split = path.intrinsic(flight.state(0.0 * SECOND))
    assert agrees(split.normal, decimal("2", METRE_PER_SECOND_SQUARED))
    assert agrees(split.radius, decimal("12.5", METRE))  # v²/a_n = 25/2
    assert split.signed is None
    assert isinstance(split.centre, Vector)
