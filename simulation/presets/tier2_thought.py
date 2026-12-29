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
cab. Each is built from its program, worlds/tier2/KEY.scene (language_spec.md 11.4); the four pairs of
WEIGHED_WITHOUT_WEIGHT are all named spring, one for each pair of bodies (a pair's name is per body, S4).
"""

from mathematics.core.quantity import METRE, METRE_PER_SECOND, SECOND, decimal
from mathematics.geometry.vector import Vector2
from physics.dynamics import closed_form as dynamics
from mathematics.core.units_dynamics import KILOGRAM, NEWTON
from simulation.datasets import find
from simulation.presets.preset import Preset
from simulation.presets.programs import from_programs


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


TIER2_THOUGHT_PRESETS = from_programs(
    2, ("THIRD_LAW_SWITCHED_OFF", "WEIGHED_WITHOUT_WEIGHT", "HAMMER_AND_FEATHER", "FALLING_ELEVATOR")
)
