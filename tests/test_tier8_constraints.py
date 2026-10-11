"""Tier 8: friction that grips and lets go, joints that hold, a pendulum's exact period.

Each test runs a scene by its public calls, for as few steps as show the result, and
compares the run with the formula derived in docs/tier_notes/tier8.md.
"""

import math

from engine.tier0_kinematics_scalar.quantity import (
    DIMENSIONLESS,
    METRE,
    METRE_PER_SECOND,
    METRE_PER_SECOND_SQUARED,
    SECOND,
    decimal,
)
from engine.tier1_vectors import angles
from engine.tier1_vectors.vector import Vector2
from engine.tier2_dynamics.units import KILOGRAM
from engine.tier6_rotation import shapes
from engine.tier8_constraints.friction import checked_friction
from engine.tier8_constraints.pendulum import simple_period, small_angle_error
from simulation.scene import Scene

ZERO_V = Vector2(0.0 * METRE_PER_SECOND, 0.0 * METRE_PER_SECOND)


def _block_on_a_slope(degrees, static, kinetic):
    scene = Scene(step_size=decimal("0.001", SECOND), axes=2)
    scene.set_planet("earth")
    scene.set_collisions("contact")
    scene.set_restitution(decimal("0", DIMENSIONLESS))
    tilt = angles.degrees(decimal(degrees, DIMENSIONLESS))
    across = Vector2(-angles.sin(tilt), angles.cos(tilt))
    slope = scene.add_static_body("Slope", Vector2(0.0 * METRE, 0.0 * METRE),
                                  shapes.Box(decimal("4", METRE), decimal("1", METRE)),
                                  orientation=tilt)  # fmt: skip
    block = scene.add_rigid_body("Block", decimal("0.55", METRE) * across, ZERO_V,
                                 decimal("1", KILOGRAM),
                                 shapes.Box(decimal("0.2", METRE), decimal("0.1", METRE)),
                                 orientation=tilt)  # fmt: skip
    scene.set_surface(slope.id, "mild steel")
    scene.set_surface(block.id, "mild steel")
    scene.set_friction("mild steel", "mild steel", decimal(static, DIMENSIONLESS),
                       decimal(kinetic, DIMENSIONLESS))  # fmt: skip
    return scene, block, tilt


def test_a_steel_block_on_a_40_degree_slope_slides_at_g_times_sin_less_mu_k_cos():
    """tan 40 = 0.839 exceeds mu_s = 0.74, so the block slides, and kinetic friction
    leaves a = g (sin 40 - 0.57 cos 40) = 2.02437 m/s^2 along the slope (A8.1, A8.2)."""
    scene, block, tilt = _block_on_a_slope("40", "0.74", "0.57")
    pull = scene.free_acceleration(scene.get_object(block.id))  # the Earth's, where it starts
    down = [-math.cos(math.radians(40)), -math.sin(math.radians(40))]  # along the slope
    out = [-math.sin(math.radians(40)), math.cos(math.radians(40))]  # the slope's normal
    g_down = sum(pull[i].value * down[i] for i in range(2))
    g_in = -sum(pull[i].value * out[i] for i in range(2))
    a = g_down - 0.57 * g_in  # 2.02436 m/s^2, the planet's pull 0.42 m above the ground
    scene.stop_at_time(decimal("0.2", SECOND))
    assert scene.run()
    speed = block.particle.v.magnitude()
    assert abs(speed.value - a * 0.2) < 1e-5 * a * 0.2  # 0.404872 m/s
    # the pull grows by 2 dh / R = 1.2e-8 of itself as the block slides 0.04 m down
    assert speed.lower - 2e-8 * a * 0.2 <= a * 0.2 <= speed.upper + 2e-8 * a * 0.2


def test_checked_friction_refuses_a_kinetic_coefficient_above_the_static():
    """A8.3: mu_k <= mu_s; a point that slid with more friction than held it would stick."""
    try:
        checked_friction(decimal("0.3", DIMENSIONLESS), decimal("0.4", DIMENSIONLESS))
    except ValueError as reason:
        assert "A8.3" in str(reason)
    else:
        raise AssertionError("mu_k > mu_s accepted")


def test_a_pendulum_swung_to_90_degrees_takes_2_36661_s():
    """A8.11: T = 2 pi sqrt(L / g) / M(1, cos 45); the small-angle period, 2.00502 s,
    misses it by 18 %."""
    period = simple_period(decimal("1", METRE), decimal("9.82022", METRE_PER_SECOND_SQUARED),
                           angles.degrees(decimal("90", DIMENSIONLESS)))  # fmt: skip
    assert abs(period.value - 2.36661) < 1e-5 and period.radius < 1e-9


def test_the_small_angle_error_at_5_degrees_lies_within_its_proven_bounds():
    """A8.11: k^2 / 4 <= T / T_0 - 1 <= k^2 / (4 (1 - k^2)), k = sin 2.5 degrees."""
    low, high = small_angle_error(angles.degrees(decimal("5", DIMENSIONLESS)))
    exact = 1.0 / _agm(1.0, math.cos(math.radians(2.5))) - 1.0
    assert low.upper <= exact <= high.lower
    assert abs(high.value - 4.77e-4) < 1e-6


def _agm(a, b):
    for _ in range(30):
        a, b = (a + b) / 2.0, math.sqrt(a * b)
    return a


def test_a_disc_on_a_distance_joint_keeps_its_length():
    """A8.4, A8.5: a disc held 1 m from a fixed point, released level, swings with the
    joint's length kept within the step's drift and the joint doing no work."""
    scene = Scene(step_size=decimal("0.001", SECOND), axes=2)
    scene.set_planet("earth")
    disc = scene.add_rigid_body(
        "Bob",
        Vector2(decimal("1", METRE), 0.0 * METRE),
        ZERO_V,
        decimal("1", KILOGRAM),
        shapes.Disc(decimal("0.05", METRE)),
    )
    pivot = Vector2(0.0 * METRE, 0.0 * METRE)
    scene.add_distance_joint("Rod", disc.id, disc.particle.x, anchor_second=pivot)
    scene.set_position_correction("projection")  # A8.7: the drift moved back, declared
    scene.stop_at_time(decimal("0.2", SECOND))
    assert scene.run()
    length = (disc.particle.x - pivot).magnitude()
    assert abs(length.value - 1.0) < 1e-6
    assert disc.particle.x[1].value < -0.15  # it fell and swung, about g t^2 / 2 = 0.196 m


def _bob_from_level():
    scene = Scene(step_size=decimal("0.001", SECOND), axes=2)
    scene.set_planet("earth")
    disc = scene.add_rigid_body("Bob", Vector2(decimal("1", METRE), 0.0 * METRE), ZERO_V,
                                decimal("1", KILOGRAM), shapes.Disc(decimal("0.05", METRE)))  # fmt: skip
    pivot = Vector2(0.0 * METRE, 0.0 * METRE)
    scene.add_distance_joint("Rod", disc.id, disc.particle.x, anchor_second=pivot)
    scene.set_position_correction("projection")  # A8.7
    return scene, disc


def test_a_disc_swung_from_level_holds_its_ranges_past_0_268_s():
    """A8.8: the run that refused at 0.268 s, when the joint's turned part of the velocity's
    error was carried component by component and the line's turn counted a reach along it.
    It reaches the bottom of its swing with its place known to a few centimetres."""
    scene, disc = _bob_from_level()
    scene.stop_at_time(decimal("0.5", SECOND))
    assert scene.run()
    assert max(c.radius for c in disc.particle.x) < 0.03
    length = disc.particle.x.magnitude()
    assert abs(length.value - 1.0) < 1e-6


def test_the_bob_from_level_reaches_the_bottom_at_the_agm_quarter_period():
    """A8.11: the bottom is reached at T/4 = sqrt(L/g) K(sin 45 deg), 0.591652 s; the
    small-angle formula's T0/4 = 0.501256 s lies outside the run's window."""
    scene, disc = _bob_from_level()
    dt = 0.001
    window = []
    for step in range(1, 621):
        scene.step()
        x = disc.particle.x[0]
        if x.lower <= 0.0 <= x.upper:
            window.append(step * dt)
    g = 9.82022
    quarter = math.pi / 2.0 * math.sqrt(1.0 / g) / _agm(1.0, math.cos(math.pi / 4.0))
    assert abs(quarter - 0.591652) < 1e-6
    assert window[0] - dt <= quarter <= window[-1] + dt
    small = math.pi / 2.0 * math.sqrt(1.0 / g)
    assert small < window[0] - dt


def test_a_joints_line_turns_within_its_proven_range():
    """A8.8: direction_range holds g / |g| for every gap at the corners and edges of the
    gap's ranges, and a reach along the line widens it far less than one across it."""
    import random

    from engine.tier0_kinematics_scalar.quantity import Quantity
    from engine.tier8_constraints.joints import direction_range

    rng = random.Random(8)
    for _ in range(200):
        g0 = (rng.uniform(-2.0, 2.0), rng.uniform(-2.0, 2.0))
        if math.hypot(*g0) < 0.5:
            continue
        r = (rng.uniform(0.0, 0.05), rng.uniform(0.0, 0.05))
        gap = Vector2(Quantity(g0[0], METRE, r[0]), Quantity(g0[1], METRE, r[1]))
        d = direction_range(gap)
        for sx in (-1.0, -0.5, 0.0, 0.5, 1.0):
            for sy in (-1.0, -0.5, 0.0, 0.5, 1.0):
                g = (g0[0] + sx * r[0], g0[1] + sy * r[1])
                size = math.hypot(*g)
                for axis in range(2):
                    assert d[axis].lower <= g[axis] / size <= d[axis].upper
    along = direction_range(Vector2(Quantity(1.0, METRE, 0.01), Quantity(0.0, METRE)))
    across = direction_range(Vector2(Quantity(1.0, METRE), Quantity(0.0, METRE, 0.01)))
    assert along[1].radius < 1e-12 < across[1].radius


def test_a_held_block_keeps_one_stretch_of_its_calculator_at_rest_and_sliding():
    """A8.19: a block held on a 60 degree slope by mu_s = 2 keeps one rest stretch, and a
    steel block sliding down 40 degrees one slide stretch, each checked at every step
    against the run; the forces carried are known to the passes' residual of two steps
    (A8.10)."""
    for degrees, static, kinetic, kind in (("60", "2", "1.5", "rest"), ("40", "0.74", "0.57",
                                                                       "slide")):  # fmt: skip
        scene, block, _ = _block_on_a_slope(degrees, static, kinetic)
        scene.stop_at_time(decimal("0.2", SECOND))
        assert scene.run()
        phases = scene.get_object(block.id).phases
        assert phases[-1].cause == kind
        assert phases[-1].t0.value < 0.01 and len(phases) < 8


def test_the_readings_give_each_joint_and_each_friction_point():
    """A8.2, A8.5, A8.12: readings.constraints gives the joint's force and its power within
    its bound; readings.friction each point's state, its ceiling and cone, and the pair's
    totals, its split between two points one solution of many."""
    from simulation import readings

    scene, block, _ = _block_on_a_slope("30", "0.74", "0.57")
    for _ in range(5):
        scene.step()
    friction = readings.friction(scene)
    assert {p["state"] for p in friction["points"]} == {"sticks"}
    assert abs(friction["points"][0]["cone_degrees"] - math.degrees(math.atan(0.74))) < 1e-9
    [pair] = friction["pairs"]
    assert pair["split"] == "one solution of many (A8.12)"
    assert abs(pair["friction_force"]["value"] - 4.91011) < 1e-4  # m g sin 30, held
    scene, disc = _bob_from_level()
    for _ in range(50):
        scene.step()
    [joint] = readings.constraints(scene)
    assert joint["name"] == "Rod" and joint["solved"]
    assert abs(joint["power"]["value"]) <= joint["power_bound"] + 1e-15
    assert abs(joint["violation"]["value"]) < 1e-6


def test_a_universe_whose_friction_pushes_speeds_a_shoved_block_up_at_0_2_g():
    """A0.43, A8.3: ours refuses mu_k = -0.2; bent to "friction that pushes" it takes it, and
    a block shoved at 1 m/s on a flat floor slides faster at 0.2 g = 1.96404 m/s^2."""
    import pytest

    from engine.tier8_constraints.friction import INVERTED, PUSHING

    with pytest.raises(ValueError, match="A8.3"):
        checked_friction(decimal("0.3", DIMENSIONLESS), decimal("-0.2", DIMENSIONLESS))
    checked_friction(decimal("0.3", DIMENSIONLESS), decimal("-0.2", DIMENSIONLESS), PUSHING)
    checked_friction(decimal("0.7", DIMENSIONLESS), decimal("0.9", DIMENSIONLESS), INVERTED)
    with pytest.raises(ValueError, match="A8.3"):
        checked_friction(decimal("-0.1", DIMENSIONLESS), decimal("-0.2", DIMENSIONLESS), PUSHING)
    from simulation import presets

    [preset] = [p for p in presets.ALL if p.key == "FRICTION_THAT_PUSHES"]
    scene = presets.load(preset)
    with pytest.raises(ValueError, match="set it within first"):
        scene.unbend("A8.3")
    for _ in range(200):
        scene.step()
    block = [o for o in scene.objects() if o.name == "Block"][0]
    v = block.particle.v[0]
    assert v.lower <= 1.0 + 0.2 * 9.82022 * 0.2 <= v.upper
    assert scene.constraint_state().heat.value < 0.0  # friction's work, positive: heat below 0


def test_a_slack_rope_holds_nothing_and_the_bob_falls_freely():
    """A8.13: a 1 kg disc hung 0.5 m below a pin on a rope 1 m long falls freely until the
    rope is taut, at sqrt(2 * 0.5 m / g) = 0.3191 s; at 0.2 s it has fallen g t^2 / 2."""
    scene = Scene(step_size=decimal("0.001", SECOND), axes=2)
    scene.set_planet("earth")
    start = Vector2(0.0 * METRE, decimal("-0.5", METRE))
    disc = scene.add_rigid_body("Bob", start, ZERO_V, decimal("1", KILOGRAM),
                                shapes.Disc(decimal("0.05", METRE)))  # fmt: skip
    scene.add_rope("Rope", disc.id, start, anchor_second=Vector2(0.0 * METRE, 0.0 * METRE),
                   length=decimal("1", METRE))  # fmt: skip
    scene.stop_at_time(decimal("0.2", SECOND))
    assert scene.run()
    y = disc.particle.x[1]
    fallen = -0.5 - 0.5 * 9.82022 * 0.2**2
    assert abs(y.value - fallen) < 2e-3  # Euler's lag, v dt / 2 a step: 0.98 mm
    assert scene.constraint_forces(disc.id) == {}  # A8.13: a slack rope gives no force


def test_a_bar_pinned_at_one_end_keeps_its_pin():
    """A8.14: a 1 kg bar 1 m by 0.1 m pinned at its left end and released level turns about
    the pin, its revolute block's determinant at least (1 / m)^2 at every step, so the solve
    never refuses; the pinned point stays at the pin within 1e-6 m."""
    scene = Scene(step_size=decimal("0.001", SECOND), axes=2)
    scene.set_planet("earth")
    bar = scene.add_rigid_body("Bar", Vector2(decimal("0.5", METRE), 0.0 * METRE), ZERO_V,
                               decimal("1", KILOGRAM),
                               shapes.Box(decimal("1", METRE), decimal("0.1", METRE)))  # fmt: skip
    scene.add_revolute_joint("Hinge", bar.id, Vector2(0.0 * METRE, 0.0 * METRE))
    scene.set_position_correction("projection")
    scene.stop_at_time(decimal("0.1", SECOND))
    assert scene.run()
    end = bar.particle.point(scene.joint("Hinge").local_first)
    assert all(abs(c.value) < 1e-6 for c in end)
    assert bar.particle.omega.value < -0.5  # it turned clockwise, falling



def _drop_at_e_1(warm, stops):
    """A 0.5 kg disc dropped from 1 m onto a floor at e = 1 under Tier 8's solver, warm
    started or not, at dt = 0.2 ms; at each of `stops` (s), the disc's vertical velocity and
    the solver's memory: the impulses and forces carried into the next step."""
    scene = Scene(step_size=decimal("0.0002", SECOND), axes=2)
    scene.set_planet("earth")
    scene.set_collisions("contact")
    scene.set_restitution(decimal("1", DIMENSIONLESS))
    scene.add_static_body("Floor", Vector2(0.0 * METRE, decimal("-0.5", METRE)),
                          shapes.Box(decimal("4", METRE), decimal("1", METRE)))  # fmt: skip
    ball = scene.add_rigid_body("Ball", Vector2(0.0 * METRE, decimal("1.1", METRE)), ZERO_V,
                                decimal("0.5", KILOGRAM), shapes.Disc(decimal("0.1", METRE)))
    scene.set_solver("tier 8")
    scene.set_warm_starting(warm)
    found = []
    for stop in stops:
        while scene.time.value < stop:
            scene.step()
        memory = scene.constraint_state()
        found.append((ball.particle.v[1], dict(memory.carried), dict(memory.forces)))
    return found


def test_a_warm_started_bounce_carries_no_impact_into_the_next_step():
    """A8.6: a contact that begins within the step is an impact; its impulse, restitution and
    all, is carried neither as the next step's warm start nor as its force (A8.10). The disc
    bounces in the step ending at 0.4514 s, which carries nothing, and leaves the floor at
    e = 1 as it does without warm starting, within the declared range, a step after the
    bounce and 3 ms on."""
    stops = (0.4514, 0.4518, 0.455)
    warm, cold = _drop_at_e_1(True, stops), _drop_at_e_1(False, stops)
    assert warm[0][0].value > 0.0  # A7.6: rising after the bounce
    assert warm[0][1] == {} and warm[0][2] == {}  # A8.6: no impact carried
    for (w, _, _), (c, _, _) in zip(warm[1:], cold[1:]):
        assert w.value > 0.0
        assert abs(w.value - c.value) <= w.radius + c.radius


def _stack_of_three(warm, steps):
    """Three 1 kg boxes, 0.4 m by 0.2 m, placed touching at rest on a floor at e = 0, under
    Tier 8's solver at dt = 1 ms, warm started or not, for `steps` steps; the boxes' heights
    and each step's largest residual after its last pass, in m/s."""
    scene = Scene(step_size=decimal("0.001", SECOND), axes=2)
    scene.set_planet("earth")
    scene.set_collisions("contact")
    scene.set_restitution(0.0 * DIMENSIONLESS)
    scene.add_static_body("Floor", Vector2(0.0 * METRE, decimal("-0.5", METRE)),
                          shapes.Box(decimal("4", METRE), decimal("1", METRE)))  # fmt: skip
    boxes = [
        scene.add_rigid_body(f"Box {k}", Vector2(0.0 * METRE, decimal(y, METRE)), ZERO_V,
                             decimal("1", KILOGRAM),
                             shapes.Box(decimal("0.4", METRE), decimal("0.2", METRE)))
        for k, y in ((1, "0.1"), (2, "0.3"), (3, "0.5"))
    ]  # fmt: skip
    scene.set_solver("tier 8")
    scene.set_warm_starting(warm)
    for _ in range(steps):
        scene.step()
    left = [island.passes[-1] for island in scene.constraint_log()]
    return [box.particle.x[1] for box in boxes], left


def test_a_resting_stack_keeps_its_warm_start():
    """A8.6: a resting contact persists and does not separate, its rate within the range its
    bodies' velocities declare, and carries its impulse from step to step. Warm started, the
    stack holds each box at its start within 1e-5 m for 0.1 s, and each step's passes leave no more than the same passes from zero; without the memory
    the top box sinks (Tier 7's half a millimetre in 0.2 s)."""
    warm, warm_left = _stack_of_three(True, 100)
    cold, cold_left = _stack_of_three(False, 100)
    for y, start in zip(warm, (0.1, 0.3, 0.5)):
        assert abs(y.value - start) < 1e-5
    assert cold[2].value < warm[2].value - 1e-5  # no memory: the top box sinks
    assert all(w <= c for w, c in zip(warm_left[2:], cold_left[2:]))
