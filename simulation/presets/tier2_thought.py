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
cab. Each is built from its program, worlds/tier2/KEY.scene (language_spec.md 11.4), except
WEIGHED_WITHOUT_WEIGHT, whose pairs the program's one namespace of pair names refuses (E301): its build function
calls the Scene's public methods and nothing else.
"""

from mathematics.quantity import METRE, METRE_PER_SECOND, SECOND, decimal
from mathematics.vector import Vector2
from physics.dynamics import closed_form as dynamics
from mathematics.units_dynamics import KILOGRAM, NEWTON
from simulation.datasets import find
from simulation.presets.preset import Preset
from simulation.presets.programs import from_programs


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


TIER2_THOUGHT_PRESETS = from_programs(2, ("THIRD_LAW_SWITCHED_OFF",)) + [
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
] + from_programs(2, ("HAMMER_AND_FEATHER", "FALLING_ELEVATOR"))
