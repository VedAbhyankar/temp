"""Tier 4's thought experiments: what momentum allows, what it forbids, and why it is kept.

A ball falls to the Earth, and the Earth, a body of the scene, rises to meet it: their
momentum is kept, as the symmetry of space promises, while the same fall in a pull fixed
in space keeps none. Newton's cradle laid flat: two balls in, two balls out, the one
outcome that keeps both momentum and kinetic energy. A ping-pong ball riding on a
basketball, both dropped onto a very heavy body, leaves at nearly three times their
speed. An astronaut adrift 20 m from her station gets home only by throwing her wrench
away. Baron Munchhausen, beneath his horse as both fall, heaves it up: the horse rises,
the Baron is hurled down, and their centre of mass falls exactly as a stone does. Newton's
own pendulum collisions, his three worked cases, set beside the precision he states for
them. Each build function calls the Scene's public methods and nothing else, written out
in full so its explainer can show the very same code.

Derivations: docs/tier_notes/tier4.md.
"""

from engine.tier0_kinematics_scalar.quantity import (
    DIMENSIONLESS,
    METRE,
    METRE_PER_SECOND,
    SECOND,
    Quantity,
    decimal,
)
from engine.tier1_vectors.vector import Vector2
from engine.tier2_dynamics.units import KILOGRAM, NEWTON
from engine.tier6_rotation import shapes
from engine.tier7_collision.impulse import impulse
from simulation.datasets import find
from simulation.presets.preset import Preset


def the_earth_recoils(scene):
    scene.set_axes(2)
    scene.set_step_size(decimal("0.001", SECOND))
    scene.set_integrator("velocity verlet")
    scene.set_gravitation(True)
    scene.add_body(
        "Earth",
        x=Vector2(0.0 * METRE, decimal("-6371008.8", METRE)),
        v=Vector2(0.0 * METRE_PER_SECOND, 0.0 * METRE_PER_SECOND),
        mass=decimal("5.9722e24", KILOGRAM),
    )
    ball = scene.add_body(
        "Ball",
        x=Vector2(0.0 * METRE, decimal("10", METRE)),
        v=Vector2(0.0 * METRE_PER_SECOND, 0.0 * METRE_PER_SECOND),
        mass=decimal("1", KILOGRAM),
    )
    scene.stop_when(scene.watch_position(ball.id, 0.0 * METRE, axis=1))


def cradle_two_in_two_out(scene):
    scene.set_axes(2)
    scene.set_step_size(decimal("0.0001", SECOND))
    scene.set_collisions("elastic")
    for name, along, speed in (
        ("Ball 1", "-0.126", "1"),
        ("Ball 2", "-0.1", "1"),
        ("Ball 3", "0", "0"),
        ("Ball 4", "0.026", "0"),
        ("Ball 5", "0.052", "0"),
    ):
        ball = scene.add_body(
            name,
            x=Vector2(decimal(along, METRE), 0.0 * METRE),
            v=Vector2(decimal(speed, METRE_PER_SECOND), 0.0 * METRE_PER_SECOND),
            mass=decimal("0.1", KILOGRAM),
            radius=decimal("0.0125", METRE),
        )
        if name in ("Ball 4", "Ball 5"):
            scene.watch_position(ball.id, decimal("0.2", METRE), axis=0)
    scene.stop_at_time(decimal("0.3", SECOND))


def stacked_ball_drop(scene):
    scene.set_axes(2)
    scene.set_step_size(decimal("0.001", SECOND))
    scene.set_planet("earth")
    scene.set_collisions("elastic")
    at_rest = Vector2(0.0 * METRE_PER_SECOND, 0.0 * METRE_PER_SECOND)
    ground = scene.add_body(
        "Heavy body",
        x=Vector2(0.0 * METRE, decimal("-10", METRE)),
        v=at_rest,
        mass=decimal("1e9", KILOGRAM),
        radius=decimal("10", METRE),
    )
    basketball = scene.add_body(
        "Basketball",
        x=Vector2(0.0 * METRE, decimal("1.12", METRE)),
        v=at_rest,
        mass=decimal("0.6", KILOGRAM),
        radius=decimal("0.12", METRE),
    )
    ping_pong = scene.add_body(
        "Ping-pong ball",
        x=Vector2(0.0 * METRE, decimal("1.26", METRE)),
        v=at_rest,
        mass=decimal("0.0027", KILOGRAM),
        radius=decimal("0.02", METRE),
    )
    scene.unregister("planet", ground.id)
    scene.watch_velocity(basketball.id, 0.0 * METRE_PER_SECOND, axis=1)
    scene.stop_when(scene.watch_velocity(ping_pong.id, 0.0 * METRE_PER_SECOND, axis=1))


def astronaut_throws_a_wrench(scene):
    scene.set_axes(2)
    scene.set_step_size(decimal("0.02", SECOND))
    at_rest = Vector2(0.0 * METRE_PER_SECOND, 0.0 * METRE_PER_SECOND)
    station = scene.add_body(
        "Station",
        x=Vector2(decimal("-20", METRE), 0.0 * METRE),
        v=at_rest,
        mass=decimal("420000", KILOGRAM),
    )
    astronaut = scene.add_body(
        "Astronaut",
        x=Vector2(0.0 * METRE, 0.0 * METRE),
        v=at_rest,
        mass=decimal("100", KILOGRAM),
    )
    wrench = scene.add_body(
        "Wrench",
        x=Vector2(0.0 * METRE, 0.0 * METRE),
        v=at_rest,
        mass=decimal("2", KILOGRAM),
    )
    throw = Vector2(decimal("100", NEWTON), 0.0 * NEWTON)
    scene.set_force_pair(wrench.id, astronaut.id, "throw", throw)
    scene.schedule_force_pair(wrench.id, astronaut.id, decimal("0.2", SECOND), "throw", None)
    scene.stop_when(scene.watch_meeting(astronaut.id, station.id, axis=0))


def munchhausen(scene):
    scene.set_axes(2)
    scene.set_step_size(decimal("0.001", SECOND))
    scene.set_planet("earth")
    at_rest = Vector2(0.0 * METRE_PER_SECOND, 0.0 * METRE_PER_SECOND)
    horse = scene.add_body(
        "Horse",
        x=Vector2(0.0 * METRE, decimal("3", METRE)),
        v=at_rest,
        mass=decimal("500", KILOGRAM),
    )
    baron = scene.add_body(
        "Baron",
        x=Vector2(0.0 * METRE, decimal("1.55", METRE)),
        v=at_rest,
        mass=decimal("80", KILOGRAM),
    )
    scene.add_body(
        "Stone",
        x=Vector2(decimal("2", METRE), decimal("2.8", METRE)),
        v=at_rest,
        mass=decimal("10", KILOGRAM),
    )
    heave = Vector2(0.0 * NEWTON, decimal("6000", NEWTON))
    scene.set_force_pair(horse.id, baron.id, "heave", heave)
    scene.schedule_force_pair(horse.id, baron.id, decimal("0.2", SECOND), "heave", None)
    scene.stop_at_time(decimal("0.6", SECOND))


def newtons_pendulum_collisions(scene):
    scene.set_axes(2)
    scene.set_step_size(decimal("0.0002", SECOND))
    scene.set_collisions("contact")
    wool = decimal("5", DIMENSIONLESS) / decimal("9", DIMENSIONLESS)
    for case, height, before_a, before_b, e in (
        ("1", "1", "0.9", "0", wool),
        ("2", "0", "1.2", "-0.6", wool),
        ("3", "-1", "1.4", "0.5", decimal("1", DIMENSIONLESS)),
    ):
        a = scene.add_rigid_body(
            f"A, case {case}",
            x=Vector2(decimal("-0.3", METRE), decimal(height, METRE)),
            v=Vector2(decimal(before_a, METRE_PER_SECOND), 0.0 * METRE_PER_SECOND),
            mass=decimal("1", KILOGRAM),
            shape=shapes.Disc(decimal("0.1", METRE)),
        )
        b = scene.add_rigid_body(
            f"B, case {case}",
            x=Vector2(decimal("0.3", METRE), decimal(height, METRE)),
            v=Vector2(decimal(before_b, METRE_PER_SECOND), 0.0 * METRE_PER_SECOND),
            mass=decimal("1", KILOGRAM),
            shape=shapes.Disc(decimal("0.1", METRE)),
        )
        scene.set_pair_restitution(a.id, b.id, e)
    scene.stop_at_time(decimal("0.6", SECOND))


def _velocity_before(scene, body):
    """A body's velocity along the line of the cases, as the run began, with its range."""
    trace = scene.trace(body.id)
    return Quantity(trace.column("v", 0)[0], METRE_PER_SECOND, trace.radii("v", 0)[0])


def descartes(before_a, before_b):
    """Equal bodies' velocities after meeting, by Descartes's rules of 1644: the quantity of
    motion, size times speed, kept as a sum of magnitudes.

    Rule 6, B at rest: A comes back with 3/4 of its speed and B leaves with 1/4. Rule 3,
    head on at unequal speeds: both go the faster's way at the mean of the two speeds.
    Rule 7, one way: both go on at the mean of the two velocities. (A0.40)"""
    quarter = decimal("0.25", DIMENSIONLESS)
    if before_b.value == 0.0:
        return before_a * (quarter * -3.0), before_a * quarter
    if before_a.value * before_b.value < 0.0:
        mean = (abs(before_a) + abs(before_b)) * 0.5
        way = 1.0 if abs(before_a.value) > abs(before_b.value) else -1.0
        return mean * way, mean * way
    mean = (before_a + before_b) * 0.5
    return mean, mean


DESCARTES_RULE = {"1": 6, "2": 3, "3": 7}


def kept_in_newtons_collisions(scene):
    """Each case's imbalance of the two changes of motion, (Δp_A + Δp_B) / p_A before, beside
    Newton's stated precision (A0.40): by the third law, through Tier 7's impulse
    j = (1 + e) max(-u, 0) / K (A2.18, A7.5), and by Descartes's rules.

    Exactly, the third law's two changes cancel; its range is the rounding alone."""
    bodies = scene.objects()
    measurement = find("NEWTON_COLLISIONS")["momentum imbalance, pendulums"]
    rows = []
    for a, b in zip(bodies[0::2], bodies[1::2]):
        case = a.name.rsplit(" ", 1)[-1]
        va, vb = _velocity_before(scene, a), _velocity_before(scene, b)
        before = a.mass * va
        k = 1.0 / a.mass + 1.0 / b.mass
        j = impulse(vb - va, k, scene.pair_restitution(a.id, b.id))
        newton = ((j * -1.0) + j) / before
        rows.append((f"Newton, case {case}: equal and opposite changes (A2.18)", newton,
                     measurement))  # fmt: skip
        after_a, after_b = descartes(va, vb)
        cartesian = (a.mass * (after_a - va) + b.mass * (after_b - vb)) / before
        rule = DESCARTES_RULE[case]
        rows.append((f"Descartes, case {case}: rule {rule}, size times speed kept", cartesian,
                     measurement))  # fmt: skip
    return rows


TIER4_THOUGHT_PRESETS = [
    Preset(
        "THE_EARTH_RECOILS",
        "The Earth rises to meet a falling ball",
        "A 1 kg ball falls 10 m to an Earth that is a body of the scene: in 1.43 s it gains "
        "14 kg m/s downward and the Earth as much upward, at 2.3e-24 m/s; the pair keeps its "
        "momentum, which the same fall in a pull fixed in space does not.",
        the_earth_recoils,
        focus="Ball",
        view="plane",
        strobe=decimal("0.25", SECOND),
        tier=4,
    ),
    Preset(
        "CRADLE_TWO_IN_TWO_OUT",
        "Two balls in, two balls out",
        "Newton's cradle laid flat: two 0.1 kg balls at 1 m/s strike three at rest, a "
        "millimetre apart; two balls leave at 1 m/s, the only outcome that keeps 0.2 kg m/s of "
        "momentum and 0.1 J of kinetic energy at once.",
        cradle_two_in_two_out,
        focus="Ball 5",
        view="plane",
        tier=4,
    ),
    Preset(
        "STACKED_BALL_DROP",
        "A ping-pong ball on a basketball",
        "A ping-pong ball riding on a basketball, both dropped 1 m onto a very heavy body in "
        "the Earth's real pull: the basketball's rebound meets the ping-pong ball head on and "
        "sends it up at nearly three times the speed, to nearly nine times the height.",
        stacked_ball_drop,
        focus="Ping-pong ball",
        view="plane",
        tier=4,
    ),
    Preset(
        "ASTRONAUT_THROWS_A_WRENCH",
        "An astronaut throws her wrench",
        "Adrift 20 m from her station, a 100 kg astronaut throws a 2 kg wrench away at 10 m/s "
        "and drifts home at 0.2 m/s in 100 s: momentum, zero before, is zero after.",
        astronaut_throws_a_wrench,
        focus="Astronaut",
        view="plane",
        strobe=decimal("10", SECOND),
        tier=4,
    ),
    Preset(
        "MUNCHHAUSEN",
        "Baron Munchhausen heaves his horse up",
        "Falling, the Baron heaves his horse up with 6000 N for 0.2 s: the horse rises, the "
        "Baron is hurled down, and their centre of mass falls exactly as the stone beside them.",
        munchhausen,
        focus="Horse",
        view="plane",
        strobe=decimal("0.1", SECOND),
        tier=4,
    ),
    Preset(
        "NEWTONS_PENDULUM_COLLISIONS",
        "Newton's pendulum collisions",
        "Newton's three worked cases from the Principia, equal balls meeting with 9 and 0, 12 "
        "and -6, 14 and 5 parts of motion: they leave with 2 and 7, -2 and 8, 5 and 14, the "
        "changes equal and opposite, as his pendulums showed without an error of 3 inches.",
        newtons_pendulum_collisions,
        focus="B, case 1",
        view="plane",
        tier=4,
        evidence=kept_in_newtons_collisions,
    ),
]
