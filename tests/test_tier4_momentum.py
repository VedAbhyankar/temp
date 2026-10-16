"""Tier 4: momentum, impulse, and two point masses colliding.

A 0.17 kg billiard ball rolling at 2 m/s into an identical ball at rest stops dead, and
the other leaves at 2 m/s: Tier 2's trigger, answered. A force acting for a time gives an
impulse, F dt, which is the change of momentum. Equal masses in one dimension exchange
velocities. A 2 kg body at 3 m/s sticking to a 1 kg body at rest moves on at 2 m/s, its
kinetic energy down from 9 J to 6 J. Equal masses meeting off centre in a plane leave at
right angles. Every conservation is checked by agreement of ranges.
"""

import math

import pytest

from engine.tier0_kinematics_scalar.quantity import (
    METRE,
    METRE_PER_SECOND,
    SECOND,
    DimensionError,
    Quantity,
    agrees,
    decimal,
)
from engine.tier1_vectors.vector import Vector2
from engine.tier1_vectors.vector import agrees as vectors_agree
from engine.tier2_dynamics.particle import Particle
from engine.tier2_dynamics.units import KILOGRAM, NEWTON
from engine.tier3_energy import energy
from engine.tier3_energy.units import JOULE
from engine.tier4_momentum import collisions, momentum
from engine.tier4_momentum.units import NEWTON_SECOND

MS = METRE_PER_SECOND


def at(x, y="0"):
    return Vector2(decimal(x, METRE), decimal(y, METRE))


def moving(x, y="0"):
    return Vector2(decimal(x, MS), decimal(y, MS))


def ball(x, v, mass="0.17", y="0", vy="0"):
    return Particle(x=at(x, y), v=moving(v, vy), mass=decimal(mass, KILOGRAM))


def test_a_billiard_ball_at_2m_per_s_stops_dead_and_sends_an_identical_ball_off_at_2():
    cue, target = ball("0", "2"), ball("0.057", "0")
    radius = decimal("0.0285", METRE)
    # exactly touching, the distance equal to the reach: the outward-rounded ranges cannot
    # decide it, so the answer is undecided and the steps decide it later
    assert collisions.touching(cue.x, radius, target.x, radius) != "surely not"
    assert collisions.closing(cue.x, cue.v, target.x, target.v) == "surely"
    v_cue, v_target = collisions.elastic(cue.mass, cue.x, cue.v, target.mass, target.x, target.v)

    assert vectors_agree(v_cue, moving("0")) and vectors_agree(v_target, moving("2"))


def test_momentum_is_mass_times_velocity_and_an_impulse_is_the_change_it_makes():
    cart = ball("0", "3", mass="20")
    assert NEWTON_SECOND == KILOGRAM * MS and str(NEWTON_SECOND) == "kg m/s"
    assert vectors_agree(
        momentum.momentum(cart), Vector2(decimal("60", NEWTON_SECOND), 0.0 * NEWTON_SECOND)
    )
    push = Vector2(decimal("200", NEWTON), 0.0 * NEWTON)
    kick = momentum.impulse(push, decimal("2", SECOND))
    before = momentum.momentum(cart)
    for _ in range(200):
        cart.apply_force(push)
        cart.step(decimal("0.01", SECOND))
    assert vectors_agree(momentum.momentum(cart) - before, kick)
    assert agrees(kick[0], decimal("400", NEWTON_SECOND))


def test_equal_masses_in_one_dimension_exchange_velocities_and_keep_momentum_and_energy():
    left, right = ball("0", "3", mass="1"), ball("0.1", "-1", mass="1")
    v_left, v_right = collisions.elastic(left.mass, left.x, left.v, right.mass, right.x, right.v)

    assert vectors_agree(v_left, moving("-1")) and vectors_agree(v_right, moving("3"))
    before = momentum.total_momentum([(left.mass, left.v), (right.mass, right.v)])
    after = momentum.total_momentum([(left.mass, v_left), (right.mass, v_right)])
    assert vectors_agree(before, after)
    kinetic_before = energy.kinetic(left.mass, left.v) + energy.kinetic(right.mass, right.v)
    kinetic_after = energy.kinetic(left.mass, v_left) + energy.kinetic(right.mass, v_right)
    assert agrees(kinetic_before, kinetic_after) and agrees(kinetic_after, decimal("5", JOULE))


def test_a_2kg_body_at_3m_per_s_sticking_to_1kg_at_rest_moves_on_at_2_its_energy_down_9_to_6_J():
    heavy, light = ball("0", "3", mass="2"), ball("0.1", "0", mass="1")
    together = collisions.stuck(heavy.mass, heavy.v, light.mass, light.v)

    assert vectors_agree(together, moving("2"))  # (m1 v1 + m2 v2) / (m1 + m2)
    before = momentum.total_momentum([(heavy.mass, heavy.v), (light.mass, light.v)])
    after = momentum.total_momentum([(heavy.mass, together), (light.mass, together)])
    assert vectors_agree(before, after)
    kinetic_before = energy.kinetic(heavy.mass, heavy.v) + energy.kinetic(light.mass, light.v)
    kinetic_after = energy.kinetic(heavy.mass + light.mass, together)
    assert agrees(kinetic_before, decimal("9", JOULE)) and agrees(
        kinetic_after, decimal("6", JOULE)
    )
    assert not agrees(kinetic_before, kinetic_after)  # the diagnostic catches the loss


def test_equal_masses_meeting_off_centre_in_a_plane_leave_at_right_angles():
    # The moving ball strikes the resting one with their centres 0.03 m apart sideways.
    cue, target = ball("0", "2"), ball("0.04", "0", y="0.03")
    v_cue, v_target = collisions.elastic(cue.mass, cue.x, cue.v, target.mass, target.x, target.v)

    assert agrees(v_cue.dot(v_target), 0.0 * MS * MS)  # perpendicular
    assert vectors_agree(v_cue + v_target, cue.v)  # momentum kept, equal masses
    assert agrees(v_cue.dot(v_cue) + v_target.dot(v_target), cue.v.dot(cue.v))  # energy kept
    # The target leaves along the line of centres, (4, 3)/5: at 2 x 4/5 = 1.6 m/s
    assert agrees(v_target.magnitude(), decimal("1.6", MS))
    assert vectors_agree(v_target, moving("1.28", "0.96"))


def test_bodies_touch_when_their_centres_are_nearer_than_their_radii_and_collide_when_closing():
    radius = decimal("0.5", METRE)
    assert collisions.touching(at("0"), radius, at("0.9"), radius) == "surely"
    assert collisions.touching(at("0"), radius, at("1.1"), radius) == "surely not"
    assert collisions.closing(at("0"), moving("1"), at("1"), moving("0")) == "surely"
    assert collisions.closing(at("0"), moving("-1"), at("1"), moving("0")) == "surely not"  # parting
    with pytest.raises(DimensionError):
        collisions.touching(at("0"), decimal("1", SECOND), at("1"), radius)


def test_a_body_with_a_mass_reports_its_momentum():
    cart = ball("0", "3", mass="20")
    cart.step(decimal("0.01", SECOND))
    readings = cart.telemetry()
    assert "momentum" in readings
    assert vectors_agree(
        readings["momentum"], Vector2(decimal("60", NEWTON_SECOND), 0.0 * NEWTON_SECOND)
    )


def test_the_line_of_centres_counts_the_ranges_of_the_places_once():
    # Re-opening 4. A 2.7 g ball falling at 4.43 m/s meets a 0.6 kg ball rising at 4.43 m/s
    # head on, their centres 0.1 m apart straight up, each place known to 0.22 mm along the
    # line (Euler's declared error in STACKED_BALL_DROP). The direction of the line, straight
    # up, does not change with its length: the leaving speed's range is the velocities' own.
    reach = Quantity(0.0, METRE, 2.2e-4)
    below = Vector2(decimal("0", METRE), decimal("1", METRE) + reach)
    above = Vector2(decimal("0", METRE), decimal("1.1", METRE) + reach)
    rising, falling = moving("0", "4.43"), moving("0", "-4.43")
    big, small = decimal("0.6", KILOGRAM), decimal("0.0027", KILOGRAM)
    _, leaving = collisions.elastic(big, below, rising, small, above, falling)

    m, mm = 0.6, 0.0027
    exact = 4.43 * (3 * m - mm) / (m + mm)  # v (3M - m) / (M + m), the masses as written
    assert abs(leaving[1].value - exact) < 1e-12
    assert leaving[1].radius < 1e-12  # the places' ranges no longer enter four times
    assert leaving[0].value == 0.0 and leaving[0].radius == 0.0  # nothing across the line


def test_the_line_of_centres_holds_every_direction_its_places_allow():
    # Re-opening 4: the unit normal's range encloses d / |d| for every d the ranges allow,
    # and the velocities after hold the exact ones at the corners of d's box.
    reach_x, reach_y = 1e-3, 2e-3
    first = Vector2(Quantity(0.04, METRE, reach_x), Quantity(0.03, METRE, reach_y))
    second = at("0")
    normal = collisions.line_of_centres(first, second)
    v1, v2 = moving("-2", "0.5"), moving("1", "-1")
    m1, m2 = decimal("0.17", KILOGRAM), decimal("0.4", KILOGRAM)
    after1, after2 = collisions.elastic(m1, first, v1, m2, second, v2)
    for sx in (-1, 0, 1):
        for sy in (-1, 0, 1):
            dx, dy = 0.04 + sx * reach_x, 0.03 + sy * reach_y
            size = math.hypot(dx, dy)
            nx, ny = dx / size, dy / size
            assert normal[0].lower <= nx <= normal[0].upper
            assert normal[1].lower <= ny <= normal[1].upper
            u = (-2 - 1) * nx + (0.5 + 1) * ny
            k = 2 * 0.17 * 0.4 / (0.17 + 0.4) * u
            exact1 = (-2 - k / 0.17 * nx, 0.5 - k / 0.17 * ny)
            exact2 = (1 + k / 0.4 * nx, -1 + k / 0.4 * ny)
            for got, want in zip(list(after1) + list(after2), exact1 + exact2):
                assert got.lower - 1e-12 <= want <= got.upper + 1e-12


def test_centres_that_may_coincide_leave_the_line_any_direction_and_the_run_goes_on():
    # A4.5: where the centres may coincide, the line of centres may point anywhere.
    blurred = Vector2(Quantity(0.0, METRE, 1e-3), Quantity(1e-4, METRE, 1e-3))
    normal = collisions.line_of_centres(blurred, at("0"))
    assert all(c.lower <= -1.0 and c.upper >= 1.0 for c in normal)
    after, _ = collisions.elastic(
        decimal("1", KILOGRAM), blurred, moving("-1"), decimal("1", KILOGRAM), at("0"), moving("0")
    )
    assert after[0].lower <= -1.0 <= after[0].upper and after[0].radius >= 1.0


def test_the_collision_mass_factors_hold_each_mass_once_within_one_point_oh_one_of_the_hull():
    """Sprint 10 (G2, G3, A4.3): with λ = 1, the elastic factor 2 m2 / (m1 + m2) of the first
    body's change, and the sticking velocity m1 / (m1 + m2) of v1 = (1, 0) m/s, each have a
    width at most 1.01 times the exact hull over the four corners of m1 = 1 ± 0.01 kg and
    m2 = 3 ± 0.01 kg, the ends exact (Fraction). Proof: docs/rigor/tier2_4_audit.md section 4.3."""
    from fractions import Fraction
    from itertools import product

    from engine.tier0_kinematics_scalar.quantity import Quantity

    m1 = Quantity(1.0, KILOGRAM, radius=0.01)
    m2 = Quantity(3.0, KILOGRAM, radius=0.01)
    corners = [
        (Fraction(1.0) + s * Fraction(0.01), Fraction(3.0) + t * Fraction(0.01))
        for s, t in product((-1, 1), repeat=2)
    ]
    elastic_hull = [2 * b / (a + b) for a, b in corners]
    stuck_hull = [a / (a + b) for a, b in corners]
    lo, hi = min(elastic_hull), max(elastic_hull)
    x1, x2 = decimal("1", METRE), decimal("0", METRE)
    places = (Vector2(x1, decimal("0", METRE)), Vector2(x2, decimal("0", METRE)))
    v1, v2 = Vector2(decimal("1", MS), decimal("0", MS)), Vector2(decimal("0", MS), decimal("0", MS))
    first, _ = collisions.elastic(m1, places[0], v1, m2, places[1], v2)
    # v1' = v1 - factor (v1 - v2) · n n, with n = (1, 0) and (v1 - v2) · n = 1 m/s: the drop
    # in v1's x component is the factor, in m/s
    factor = v1[0] - first[0]
    assert Fraction(factor.lower) <= lo and Fraction(factor.upper) >= hi
    assert Fraction(factor.upper) - Fraction(factor.lower) <= Fraction("1.01") * (hi - lo)
    lo, hi = min(stuck_hull), max(stuck_hull)
    together = collisions.stuck(m1, v1, m2, v2)
    assert Fraction(together[0].lower) <= lo and Fraction(together[0].upper) >= hi
    width = Fraction(together[0].upper) - Fraction(together[0].lower)
    assert width <= Fraction("1.01") * (hi - lo)


def test_touching_and_closing_are_decided_on_ranges_and_an_open_case_says_undecided():
    """Sprint 13 (D7, A4.4): the places (0 ± 0.2, 0) m and (1.05, 0) m, radii 0.5 m, give a
    distance from 0.85 to 1.25 m against a reach of 1 m, so the contact is undecided, where
    main returned False. The closing of (0 ± 1, 0) m/s against those places straddles zero
    too. Decided cases stay surely. Proof: docs/rigor/tier2_4_audit.md section 2, D7."""
    from engine.tier0_kinematics_scalar.quantity import Quantity

    radius = decimal("0.5", METRE)
    uncertain = Vector2(Quantity(0.0, METRE, radius=0.2), decimal("0", METRE))
    apart = Vector2(decimal("1.05", METRE), decimal("0", METRE))
    assert collisions.touching(uncertain, radius, apart, radius) == "undecided"
    assert collisions.touching(at("0"), radius, at("0.5"), radius) == "surely"
    assert collisions.touching(at("0"), radius, at("1.1"), radius) == "surely not"
    unsure_v = Vector2(Quantity(0.0, MS, radius=1.0), decimal("0", MS))
    assert collisions.closing(uncertain, unsure_v, apart, moving("0")) == "undecided"


def test_a_contact_under_different_pulls_gives_the_exact_step_end_velocities():
    """Sprint 12 (D12, A4.9; audit section 4.4, case 3). Two equal 1 kg balls of radius 0.5 m meet
    head on: A at 0 moving at 2 m/s, pushed by 8 N along the line; B at rest outside any pull, at
    1.00787353515625 m. The step is 2^-7 s; the contact falls at its middle, 2^-8 s, exactly
    (every number is a dyadic rational, so binary64 holds it). At the contact A is at 2 + 8 · 2^-8
    m/s and B at 0, so the exchange gives B 65/32 m/s and A 0 at the contact; at the step's end A
    has the pull's 8 · 2^-8 = 1/32 m/s and B keeps 65/32 m/s. Both exact values are computed in
    Fraction from the binary64 inputs; each body's step-end range must hold its value."""
    from fractions import Fraction

    from engine.tier0_kinematics_scalar.quantity import Quantity  # noqa: F401
    from simulation.scene import Scene

    scene = Scene(step_size=decimal("0.0078125", SECOND), axes=2)
    scene.set_collisions("elastic")
    a = scene.add_body("A", x=at("0"), v=moving("2"), mass=decimal("1", KILOGRAM), radius=decimal("0.5", METRE))
    b = scene.add_body("B", x=at("1.00787353515625"), v=moving("0"), mass=decimal("1", KILOGRAM), radius=decimal("0.5", METRE))
    scene.set_force(a.id, "push", Vector2(decimal("8", NEWTON), decimal("0", NEWTON)))
    scene.stop_at_time(decimal("0.0078125", SECOND))
    assert scene.run()
    va, vb = scene.reading(a.id).v[0], scene.reading(b.id).v[0]
    assert Fraction(va.lower) <= Fraction(1, 32) <= Fraction(va.upper)
    assert Fraction(vb.lower) <= Fraction(65, 32) <= Fraction(vb.upper)


def test_a_contact_the_step_end_leaves_open_is_decided_by_re_stepping_at_half_the_step():
    """Item 108 (A4.4): A of 1 kg, radius 0.5 m, at 0 m moving at 10 m/s, pushed by 100 N along
    the line; B of 1 kg at rest at 1.096 m, outside the push. Step 0.01 s. Euler's step ends
    A at 0.1 ± 0.005 m, so the gap's range [-0.005, 0.005] m leaves the contact open; the start
    is exact, so the cap is MOST_HALVINGS (ρ₀ is rounding alone). Re-stepped at h = 0.005 s the
    second sub-step ends A at 0.1025 ± 0.0025 m, surely past the touch at 0.096 m: the contact is
    decided, its moment within the last half-step, τ in [0, 0.005] s. The true moment solves
    10 t + 50 t² = 0.096, t_c = 0.009181 s; at the step's end A has the push's 100 (dt - t_c)
    m/s and B the exchanged 10 + 100 t_c m/s, each within its range."""
    import math

    from simulation.scene import Scene

    scene = Scene(step_size=decimal("0.01", SECOND), axes=2)
    scene.set_collisions("elastic")
    a = scene.add_body("A", x=at("0"), v=moving("10"), mass=decimal("1", KILOGRAM), radius=decimal("0.5", METRE))
    b = scene.add_body("B", x=at("1.096"), v=moving("0"), mass=decimal("1", KILOGRAM), radius=decimal("0.5", METRE))
    scene.set_force(a.id, "push", Vector2(decimal("100", NEWTON), decimal("0", NEWTON)))
    scene.stop_at_time(decimal("0.01", SECOND))
    assert scene.run()
    [found] = scene.collisions()
    assert found.plan == "decided"
    t_c = (-10 + math.sqrt(100 + 4 * 50 * 0.096)) / 100
    va, vb = scene.reading(a.id).v[0], scene.reading(b.id).v[0]
    assert va.lower <= 100 * (0.01 - t_c) <= va.upper and va.radius < 0.26
    assert vb.lower <= 10 + 100 * t_c <= vb.upper


def test_billiard_balls_that_touch_exactly_are_decided_as_touching():
    """Item 108 (A4.4): the cue ball at 0 m at 2 m/s, the object ball at rest at 1 m, radii
    0.0285 m, step 0.1 ms. At t = 0.4715 s the distance is 0.057 m to the last bits, its range
    only the rounding the steps have gathered: decided as touching, no reading covering both
    outcomes, the cue ball stopped and the object ball leaving at 2 m/s within 1e-9 m/s."""
    from simulation.scene import Scene

    scene = Scene(step_size=decimal("0.0001", SECOND), axes=2)
    scene.set_collisions("elastic")
    cue = scene.add_body("Cue", x=at("0"), v=moving("2"), mass=decimal("0.17", KILOGRAM), radius=decimal("0.0285", METRE))
    ball = scene.add_body("Ball", x=at("1"), v=moving("0"), mass=decimal("0.17", KILOGRAM), radius=decimal("0.0285", METRE))
    scene.stop_at_time(decimal("0.5", SECOND))
    assert scene.run()
    [found] = scene.collisions()
    assert found.plan == "exact"
    assert abs(scene.reading(cue.id).v[0].value) < 1e-9 and scene.reading(cue.id).v[0].radius < 1e-9
    assert abs(scene.reading(ball.id).v[0].value - 2) < 1e-9


def test_a_covered_contact_goes_on_from_its_collided_branch():
    """Owner notes 89 and 108 (A4.4): the grazing pair of test_simulation_collisions (B at
    1.001 ± 0.0005 m) reads [0, 1] m/s at the first step's end; the contact lies within the next
    step, so one step on A reads 0 m/s and B 1 m/s, each to within the rounding."""
    from engine.tier0_kinematics_scalar.quantity import Quantity
    from simulation.scene import Scene

    scene = Scene(step_size=decimal("0.001", SECOND), axes=2)
    scene.set_collisions("elastic")
    near = Vector2(Quantity(1.001, METRE, radius=0.0005), decimal("0", METRE))
    a = scene.add_body("A", x=at("0"), v=moving("1"), mass=decimal("1", KILOGRAM), radius=decimal("0.5", METRE))
    b = scene.add_body("B", x=near, v=moving("0"), mass=decimal("1", KILOGRAM), radius=decimal("0.5", METRE))
    scene.stop_at_time(decimal("0.002", SECOND))
    assert scene.run()
    [found] = scene.collisions()
    assert found.plan == "covering"
    va, vb = scene.reading(a.id).v[0], scene.reading(b.id).v[0]
    assert abs(va.value) < 1e-12 and va.radius < 1e-12
    assert abs(vb.value - 1) < 1e-12 and vb.radius < 1e-12

def test_under_another_metric_two_bodies_far_apart_and_closing_do_not_collide():
    """Review of sprint 13 (A4.4): the scene's contact under a non-Euclidean metric is decided on
    ranges like the Euclidean one. Two discs of radius 0.5 m, 3 m apart in taxicab distance and
    closing at 1 m/s, run 0.1 s: no collision (the metric branch returned a bool, which the
    scene's "surely not" test never matched, so every closing pair collided)."""
    from simulation.scene import Scene

    scene = Scene(step_size=decimal("0.01", SECOND), axes=2)
    scene.set_metric("manhattan")
    scene.set_collisions("elastic")
    mass, radius = decimal("1", KILOGRAM), decimal("0.5", METRE)
    scene.add_body("A", x=at("0"), v=moving("1"), mass=mass, radius=radius)
    scene.add_body("B", x=at("3"), v=moving("0"), mass=mass, radius=radius)
    scene.stop_at_time(decimal("0.1", SECOND))
    assert scene.run()
    assert scene.collisions() == []
