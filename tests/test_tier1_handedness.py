"""Tier 1's handedness (re-opening 12): the triple product's sign gives a frame's handedness,
a reflection gives a mirror image, and a helix and its mirror image have triple products of
opposite sign (A1.27)."""

import math

import pytest

from engine.tier0_kinematics_scalar.quantity import (
    METRE,
    METRE_PER_SECOND,
    SECOND,
    Quantity,
    decimal,
)
from engine.tier1_vectors.handedness import (
    LEFT,
    RIGHT,
    handedness,
    product,
    reflect,
    triple_product,
)
from engine.tier1_vectors.helix import helix, helix_triad
from engine.tier1_vectors.vector import AxisCountError, Vector2, Vector3
from engine.tier1_vectors.vector import agrees as vectors_agree


def unit(axis):
    values = [0.0, 0.0, 0.0]
    values[axis] = 1.0
    return Vector3(*(Quantity(v) for v in values))


X, Y, Z = unit(0), unit(1), unit(2)


def values(v):
    return [c.value for c in v.components]


def test_the_right_hand_rule_gives_x_cross_y_along_z_and_a_left_frame_reverses_it():
    assert values(product(RIGHT, X, Y)) == [0.0, 0.0, 1.0]
    assert values(product(LEFT, X, Y)) == [0.0, 0.0, -1.0]


def test_the_standard_axes_are_right_handed_and_a_left_frame_of_them_is_not():
    assert handedness(X, Y, Z) == RIGHT
    assert handedness(X, Y, Z, handed=LEFT) == LEFT
    assert triple_product(X, Y, Z).value == 1.0


def test_swapping_two_axes_turns_a_frame_over():
    assert handedness(Y, X, Z) == LEFT
    assert handedness(X, Z, Y) == LEFT


def test_a_frame_whose_triple_product_may_be_zero_has_no_handedness():
    # X, Y and X + Y lie in one plane: the triple product is exactly zero
    with pytest.raises(ValueError, match="A1.27"):
        handedness(X, Y, X + Y)


def test_a_frame_of_two_axes_is_refused():
    with pytest.raises(AxisCountError):
        triple_product(Vector2(Quantity(1.0), Quantity(0.0)), Y, Z)


def test_a_reflection_in_the_plane_z_0_turns_z_over_and_keeps_x_and_y():
    v = Vector3(Quantity(1.0, METRE), Quantity(2.0, METRE), Quantity(3.0, METRE))
    mirrored = reflect(v, Z)
    assert [c.value for c in mirrored.components] == [1.0, 2.0, -3.0]


def test_a_reflection_keeps_a_length_and_twice_gives_back_the_vector():
    normal = (X + Y) * Quantity(2.0 ** -0.5)
    v = Vector3(Quantity(3.0), Quantity(-1.0), Quantity(2.0))
    once = reflect(v, normal)
    assert once.magnitude().value == pytest.approx(v.magnitude().value, rel=1e-12)
    twice = reflect(once, normal)
    assert [c.value for c in twice.components] == pytest.approx([3.0, -1.0, 2.0], abs=1e-12)


def test_a_reflected_frame_is_left_handed_and_its_cross_products_reverse():
    mirrored = [reflect(e, Z) for e in (X, Y, Z)]
    assert handedness(*mirrored) == LEFT
    a = Vector3(Quantity(1.0), Quantity(2.0), Quantity(0.0))
    b = Vector3(Quantity(0.0), Quantity(1.0), Quantity(4.0))
    lhs = reflect(a, Z).cross(reflect(b, Z))
    rhs = reflect(a.cross(b), Z)
    assert [c.value for c in lhs.components] == pytest.approx(
        [-c.value for c in rhs.components], abs=1e-12
    )


def test_a_normal_that_is_not_a_unit_vector_is_refused():
    with pytest.raises(ValueError, match="unit vector"):
        reflect(X, Vector3(Quantity(2.0), Quantity(0.0), Quantity(0.0)))


def test_a_helix_and_its_mirror_image_have_triple_products_of_opposite_sign():
    radius, rate = Quantity(0.5, METRE), Quantity(2.0, SECOND**-1)
    climb = decimal("0.6", METRE_PER_SECOND)
    for seconds in ("0", "0.7", "3.1"):
        t = decimal(seconds, SECOND)
        v, a, j = helix_triad(radius, rate, climb, t)
        mv, ma, mj = helix_triad(radius, rate, -climb, t)
        assert triple_product(v, a, j).value == pytest.approx(4.8, abs=1e-9)
        assert triple_product(mv, ma, mj).value == pytest.approx(-4.8, abs=1e-9)
        assert handedness(v, a, j) == RIGHT and handedness(mv, ma, mj) == LEFT


def test_the_helix_triple_product_is_c_r_squared_omega_to_the_fifth_at_every_moment():
    radius, rate = Quantity(0.5, METRE), Quantity(2.0, SECOND**-1)
    climb = decimal("0.6", METRE_PER_SECOND)
    values = [
        triple_product(*helix_triad(radius, rate, climb, decimal(s, SECOND))).value
        for s in ("0.1", "1", "2", "5")
    ]
    assert values == pytest.approx([0.6 * 0.25 * 32.0] * 4, abs=1e-9)


def test_the_mirror_image_of_a_helix_is_its_reflection_through_the_plane_z_0():
    radius, rate = Quantity(0.5, METRE), Quantity(2.0, SECOND**-1)
    climb = decimal("0.6", METRE_PER_SECOND)
    right = helix(radius, rate, climb)
    mirror = helix(radius, rate, -climb)
    for seconds in ("0.4", "1.3", "2.9"):
        t = decimal(seconds, SECOND)
        mirrored = reflect(right.position(t), Z)
        for got, want in zip(mirrored.components, mirror.position(t).components):
            assert got.value == pytest.approx(want.value, abs=1e-12)


def test_the_helix_velocity_is_the_derivative_of_its_place_by_central_differences():
    radius, rate = Quantity(0.5, METRE), Quantity(2.0, SECOND**-1)
    climb = decimal("0.6", METRE_PER_SECOND)
    path = helix(radius, rate, climb)
    t, h = 0.3, 1e-5
    before = path.position(decimal(str(t - h), SECOND))
    after = path.position(decimal(str(t + h), SECOND))
    numeric = [(b.value - a.value) / (2 * h) for a, b in zip(before.components, after.components)]
    velocity = path.state(decimal(str(t), SECOND)).v
    assert numeric == pytest.approx([c.value for c in velocity.components], abs=1e-5)


def test_a_helix_with_no_climb_is_a_wheel_whose_axle_is_its_turning():
    radius, rate = Quantity(0.5, METRE), Quantity(2.0, SECOND**-1)
    wheel = helix(radius, rate, Quantity(0.0, METRE_PER_SECOND))
    t = decimal("0.8", SECOND)
    r = wheel.position(t)
    v = wheel.state(t).v
    spin = r.cross(v) * (1.0 / r.dot(r).value)
    assert [c.value for c in spin.components] == pytest.approx([0.0, 0.0, 2.0], abs=1e-9)


def test_the_helix_in_vector_notation_matches_the_component_form_at_fifty_moments():
    # r = R ê(θ) + c t ẑ, v = R ω ê(θ + π/2) + c ẑ, a = -R ω² ê(θ), j = -R ω³ ê(θ + π/2):
    # each range equals the component form's, over one turn, and v · (a × j) = c R² ω⁵.
    from engine.tier1_vectors.angles import cos, reduced, sin

    radius, rate = Quantity(-0.5, METRE), Quantity(2.0, SECOND**-1)
    climb = decimal("0.6", METRE_PER_SECOND)
    path = helix(radius, rate, climb)
    for i in range(50):
        t = decimal(repr(i * math.pi / (25.0 * rate.value)), SECOND)
        theta = reduced(rate * t)
        rw, rw2, rw3 = radius * rate, radius * rate * rate, radius * rate * rate * rate
        reference = [
            (radius * cos(theta), radius * sin(theta), climb * t),
            (-rw * sin(theta), rw * cos(theta), climb),
            (-rw2 * cos(theta), -rw2 * sin(theta), Quantity(0.0, rw2.dimension)),
            (rw3 * sin(theta), -rw3 * cos(theta), Quantity(0.0, rw3.dimension)),
        ]
        state = path.state(t)
        v, a, j = helix_triad(radius, rate, climb, t)
        assert vectors_agree(state.v, v) and vectors_agree(state.a, a)
        for vector, components in zip((state.r, v, a, j), reference):
            for axis in range(3):
                got, want = vector[axis], components[axis]
                assert (got.lower, got.upper) == pytest.approx((want.lower, want.upper), abs=1e-15)
        triple = triple_product(v, a, j)
        expected = climb * radius * radius * rate * rate * rate * rate * rate
        assert abs(triple.value - expected.value) <= 1e-9
