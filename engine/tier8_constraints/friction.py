"""Coulomb's law of friction: a static and a kinetic coefficient, and whether a point slides.

At rest, the friction at a point is whatever keeps the surfaces from sliding, up to
mu_s N; sliding, it is mu_k N against the sliding. In a flat scene the forces the law
allows fill a wedge of half-angle atan mu_s about the normal, two clamps on one number.
Derivation: docs/tier_notes/tier8.md, "Friction, an empirical law".
"""

import math

from engine.tier0_kinematics_scalar.quantity import DIMENSIONLESS, Quantity, between, require

STICKS, SLIDES = "sticks", "slides"
COULOMB = "coulomb"  # A8.3, ours: both at least zero, kinetic at most static
PUSHING = "friction that pushes"  # A8.3 bent: a kinetic coefficient below zero
INVERTED = "static below kinetic"  # A8.3 bent: kinetic above static
RULES = (COULOMB, PUSHING, INVERTED)


class Friction:
    """A pair of surfaces' coefficients: static, at rest, and kinetic, sliding (A8.1, A8.3)."""

    __slots__ = ("static", "kinetic", "rule")

    def __init__(self, static, kinetic, rule=COULOMB):
        self.static, self.kinetic = checked_friction(static, kinetic, rule)
        self.rule = rule

    def coefficient(self, state):
        """The coefficient that clamps a point in this state: mu_s sticking, mu_k sliding (A8.2)."""
        return self.static if state == STICKS else self.kinetic

    def __repr__(self):
        return f"Friction(static={self.static}, kinetic={self.kinetic})"


def checked_friction(static, kinetic, rule=COULOMB):
    """Two coefficients, plain numbers, each surely at least zero, kinetic at most static
    (A8.3), under our universe's rule.

    A negative coefficient would push along the sliding and do positive work; kinetic
    above static would let a sliding point stop and hold where it could not start. A scene
    may bend A8.3 (rule): PUSHING admits a kinetic coefficient below zero, the static one
    still at least zero; INVERTED admits kinetic above static, both at least zero.
    """
    require(static, DIMENSIONLESS, "a coefficient of static friction")
    require(kinetic, DIMENSIONLESS, "a coefficient of kinetic friction")
    if rule not in RULES:
        raise ValueError(f"a rule of friction is one of {RULES}, not {rule!r}")
    if static.lower < 0.0:  # A8.3: a sticking point's ceiling is at least zero, in every rule
        raise ValueError(
            f"a coefficient of static friction is at least zero, not {static!r}: a ceiling "
            "below zero holds nothing (A8.3)"
        )
    if rule == PUSHING and kinetic.upper < 0.0:  # A8.3 bent: friction that pushes
        return static, kinetic
    if kinetic.lower < 0.0:  # A8.3: friction opposes the sliding
        raise ValueError(
            f"a coefficient of friction is at least zero, not {static!r} and {kinetic!r}: "
            "friction that pushed along the sliding would make energy from nothing (A8.3)"
        )
    if rule == INVERTED:  # A8.3 bent: kinetic may lie above static
        return static, kinetic
    if kinetic.lower > static.upper:  # A8.3: at most the static coefficient
        raise ValueError(
            f"kinetic friction {kinetic!r} lies above static friction {static!r}: a "
            "coefficient of kinetic friction is at most the static one (A8.3)"
        )
    return static, kinetic


def sliding_state(speed):
    """Whether a point sticks or slides, from the range of its sliding speed at the start
    of the step: it sticks while the range holds zero, slides when it excludes it (A8.2)."""
    return STICKS if speed.lower <= 0.0 <= speed.upper else SLIDES  # A8.2


def angle_of_slip(static):
    """The friction wedge's half-angle, atan mu_s: the steepest slope a block stays on.

    Each end of the range is the math module's arctangent of the coefficient's end, moved
    outward by two units in the last place, more than its rounding.
    """
    require(static, DIMENSIONLESS, "a coefficient of static friction")
    low = math.atan(max(static.lower, 0.0))
    high = math.atan(static.upper)
    for _ in range(2):
        low, high = math.nextafter(low, -math.inf), math.nextafter(high, math.inf)
    return between(Quantity(low, DIMENSIONLESS), Quantity(high, DIMENSIONLESS))
