"""Tier 2's thought experiments: Newton's laws switched off, mass by pushing, Einstein's elevator.

Two pairs of pucks are pushed apart, one pair by an honest push, equal and
opposite, and one by a push on one puck alone: the honest pair's centre of mass
stays where it was, and the one-sided pair drives itself away, its momentum
growing with nothing to push against. In deep space a standard kilogram and an
unknown body are pushed apart by springs of different strengths: the inverse
ratio of their velocities is the same, 3.7, for every spring, Mach's definition
of mass. On the Moon a hammer, a falcon's feather
and an elephant are let go together and land together, as David Scott's hammer
and feather did in 1971. An elevator cab whose cable has snapped falls in the
Earth's real pull with its passenger and an apple: the apple floats beside the
passenger, apart from the few micrometres by which the pull differs across the
cab. Each build function calls the Scene's public methods and nothing else,
written out in full so its explainer can show the very same code.
"""

from engine.tier0_kinematics_scalar.quantity import (
    METRE,
    METRE_PER_SECOND,
    SECOND,
    decimal,
)
from engine.tier1_vectors.vector import Vector2
from engine.tier2_dynamics import closed_form as dynamics
from engine.tier2_dynamics.units import KILOGRAM, NEWTON
from simulation.datasets import find
from simulation.presets.preset import Preset


def third_law_switched_off(scene):
    scene.set_axes(2)
    scene.set_step_size(decimal("0.01", SECOND))
    at_rest = Vector2(0.0 * METRE_PER_SECOND, 0.0 * METRE_PER_SECOND)
    push = Vector2(decimal("6", NEWTON), 0.0 * NEWTON)
    heavy = scene.add_body(
        "Heavy puck, honest pair",
        x=Vector2(0.0 * METRE, decimal("2", METRE)),
        v=at_rest,
        mass=decimal("2", KILOGRAM),
    )
    light = scene.add_body(
        "Light puck, honest pair",
        x=Vector2(decimal("1", METRE), decimal("2", METRE)),
        v=at_rest,
        mass=decimal("1", KILOGRAM),
    )
    scene.add_body(
        "Heavy puck, one-sided pair",
        x=Vector2(0.0 * METRE, decimal("-2", METRE)),
        v=at_rest,
        mass=decimal("2", KILOGRAM),
    )
    pushed = scene.add_body(
        "Light puck, one-sided pair",
        x=Vector2(decimal("1", METRE), decimal("-2", METRE)),
        v=at_rest,
        mass=decimal("1", KILOGRAM),
    )
    scene.set_force_pair(light.id, heavy.id, "spring", push)
    scene.schedule_force_pair(light.id, heavy.id, decimal("1", SECOND), "spring", None)
    scene.set_force(pushed.id, "spring", push)
    scene.schedule_force(pushed.id, decimal("1", SECOND), "spring", None)
    scene.stop_at_time(decimal("3", SECOND))


def weighed_without_weight(scene):
    scene.set_axes(2)
    scene.set_step_size(decimal("0.01", SECOND))
    at_rest = Vector2(0.0 * METRE_PER_SECOND, 0.0 * METRE_PER_SECOND)
    pairs = (
        ("Standard kilogram, spring A", "1", "Unknown body, spring A", "3.7", "3", "10", "0.5"),
        ("Standard kilogram, spring B", "1", "Unknown body, spring B", "3.7", "1", "40", "0.25"),
        ("Unknown body, spring C", "3.7", "Second unknown, spring C", "7.4", "-1", "7.4", "1"),
        ("Standard kilogram, spring D", "1", "Second unknown, spring D", "7.4", "-3", "7.4", "1"),
    )
    for first, first_mass, second, second_mass, height, push, lasting in pairs:
        right = scene.add_body(
            first,
            x=Vector2(decimal("0.5", METRE), decimal(height, METRE)),
            v=at_rest,
            mass=decimal(first_mass, KILOGRAM),
        )
        left = scene.add_body(
            second,
            x=Vector2(decimal("-0.5", METRE), decimal(height, METRE)),
            v=at_rest,
            mass=decimal(second_mass, KILOGRAM),
        )
        spring = Vector2(decimal(push, NEWTON), 0.0 * NEWTON)
        scene.set_force_pair(right.id, left.id, "spring", spring)
        scene.schedule_force_pair(right.id, left.id, decimal(lasting, SECOND), "spring", None)
    scene.stop_at_time(decimal("2", SECOND))


def hammer_and_feather(scene):
    scene.set_axes(2)
    scene.set_step_size(decimal("0.001", SECOND))
    scene.set_planet("moon")
    for name, along, mass in (
        ("Hammer", "0", "1.32"),
        ("Feather", "0.3", "0.03"),
        ("Elephant", "3", "6000"),
    ):
        body = scene.add_body(
            name,
            x=Vector2(decimal(along, METRE), decimal("1.6", METRE)),
            v=Vector2(0.0 * METRE_PER_SECOND, 0.0 * METRE_PER_SECOND),
            mass=decimal(mass, KILOGRAM),
        )
        scene.watch_position(body.id, 0.0 * METRE, axis=1)
    scene.stop_at_time(decimal("1.5", SECOND))


def equal_falls(scene):
    """Newton's Eötvös ratio for the hammer and the feather, beside his pendulums' bound,
    allowed or excluded, and MICROSCOPE's measurement, in its standard uncertainty (A0.40).

    Each falls at its weight over its mass, m g (1/m), in the one field at the hammer's
    place: eta = 2 (a1 - a2) / (a1 + a2), zero within its rounding (A2.7). Exactly, eta is
    zero for every g, so g's nominal value serves, and the range is the rounding alone."""
    hammer, feather = scene.objects()[:2]
    g = scene.field_at(scene.reading(hammer.id).x).nominal()
    falls = [
        dynamics.acceleration(dynamics.weight(b.mass, g), b.mass)[1] for b in (hammer, feather)
    ]
    eta = (falls[0] - falls[1]) / ((falls[0] + falls[1]) * 0.5)
    theory = "Newton: the mass that weighs is the mass that resists (A2.7)"
    tests = find("FALLING")
    return [
        (theory, eta, tests["Newton's pendulums, eta"]),
        (theory, eta, tests["MICROSCOPE, eta(Ti, Pt)"]),
    ]


def falling_elevator(scene):
    scene.set_axes(2)
    scene.set_step_size(decimal("0.002", SECOND))
    scene.set_planet("earth")
    at_rest = Vector2(0.0 * METRE_PER_SECOND, 0.0 * METRE_PER_SECOND)
    scene.add_body(
        "Cab",
        x=Vector2(0.0 * METRE, decimal("100", METRE)),
        v=at_rest,
        mass=decimal("1000", KILOGRAM),
    )
    scene.add_body(
        "Passenger",
        x=Vector2(decimal("-0.5", METRE), decimal("100", METRE)),
        v=at_rest,
        mass=decimal("70", KILOGRAM),
    )
    scene.add_body(
        "Apple",
        x=Vector2(decimal("0.3", METRE), decimal("101", METRE)),
        v=at_rest,
        mass=decimal("0.2", KILOGRAM),
    )
    scene.stop_at_time(decimal("4", SECOND))


TIER2_THOUGHT_PRESETS = [
    Preset(
        "THIRD_LAW_SWITCHED_OFF",
        "Newton's third law switched off",
        "Two pairs of pucks, 2 kg and 1 kg, pushed apart for 1 s by 6 N: the honest pair's "
        "momentum stays zero and its centre of mass stays put; the pair whose push acts on "
        "one puck alone gains 6 kg m/s and drives itself away at 2 m/s.",
        third_law_switched_off,
        focus="Light puck, one-sided pair",
        view="plane",
        strobe=decimal("0.5", SECOND),
        tier=2,
    ),
    Preset(
        "WEIGHED_WITHOUT_WEIGHT",
        "Weighing without weight",
        "In deep space, with nothing to weigh against, a standard kilogram and an unknown "
        "body pushed apart by a spring move off at 5 and 1.35 m/s, and by a stiffer spring at "
        "10 and 2.70 m/s: the ratio, 3.7, is the body's mass in kilograms, whatever the spring.",
        weighed_without_weight,
        focus="Unknown body, spring A",
        view="plane",
        strobe=decimal("0.5", SECOND),
        tier=2,
    ),
    Preset(
        "HAMMER_AND_FEATHER",
        "The hammer and the feather on the Moon",
        "Apollo 15's drop: a 1.32 kg hammer, a 0.03 kg feather and a 6 t elephant let go from "
        "1.6 m in the Moon's real pull land together at 1.40363 s.",
        hammer_and_feather,
        focus="Feather",
        view="plane",
        strobe=decimal("0.25", SECOND),
        tier=2,
        evidence=equal_falls,
    ),
    Preset(
        "FALLING_ELEVATOR",
        "The falling elevator",
        "Einstein's elevator: a cab, its passenger and an apple fall 78.6 m in 4 s in the "
        "Earth's real pull, and the apple stays beside the passenger to within micrometres.",
        falling_elevator,
        focus="Apple",
        view="plane",
        strobe=decimal("0.5", SECOND),
        tier=2,
    ),
]
