"""Two point masses colliding, worked in closed form with no numerical method (spec, Tier 4).

A body is a point with a mass, and a radius that says only whether two bodies touch
(A4.4). Bodies that touch while closing collide in an instant, along the line through
their centres (A4.5). An elastic collision keeps momentum and kinetic energy (A4.6).
Bodies that stick keep momentum and lose kinetic energy (A4.7).

The reaction, the impulse the first body takes as a multiple of the one it gives, is 1 in
our universe (A4.3); a universe may bend it (docs/UNIVERSES.md).

Derivation: docs/tier_notes/tier4.md, "When two bodies collide" and the two sections after.
"""

from engine.tier0_kinematics_scalar.quantity import (
    DIMENSIONLESS,
    METRE,
    METRE_PER_SECOND,
    Quantity,
    require,
)
from engine.tier1_vectors.vector import AxisCountError
from engine.tier2_dynamics.closed_form import POSITIVE, checked_mass, checked_total, checked_vector

PAIR = Quantity(1.0, DIMENSIONLESS)  # our universe's reaction: the impulses a pair (A4.3)
REACTIONS = (0.0, 2.0)  # the reactions a universe may bend to, as plain numbers (A4.3)


def checked_reaction(reaction):
    """The reaction, a plain number surely within 0 and 2; 1 in our universe (A4.3).

    Below 0 both bodies would be pushed the same way; at 0 the first feels nothing.
    """
    require(reaction, DIMENSIONLESS, "a reaction")
    if reaction.lower < REACTIONS[0] or reaction.upper > REACTIONS[1]:  # A4.3
        raise ValueError(f"a collision's reaction lies within 0 and 2, not {reaction!r} (A4.3)")
    return reaction


def touching(x1, r1, x2, r2):
    """Whether two bodies' centres are no farther apart than the sum of their radii (A4.4).

        |x1 - x2|² <= (r1 + r2)²

    It is decided on the nominal values the steps reached, as an event is noticed.
    """
    _positions(x1, x2)
    reach = require(r1, METRE, "a radius") + require(r2, METRE, "a radius")
    gap = x1 - x2
    return gap.dot(gap).value <= (reach * reach).value


def closing(x1, v1, x2, v2):
    """Whether two bodies are drawing nearer, on the nominal values (A4.5).

        (v1 - v2) · (x1 - x2) < 0

    Touching bodies that are parting do not collide.
    """
    _positions(x1, x2)
    checked_vector(v1, METRE_PER_SECOND, "a velocity")
    checked_vector(v2, METRE_PER_SECOND, "a velocity")
    return (v1 - v2).dot(x1 - x2).value < 0.0


def elastic(m1, x1, v1, m2, x2, v2, reaction=PAIR, signs=POSITIVE):
    """The two velocities after an elastic collision of two point masses (A4.5, A4.6).

        v1' = v1 - 2 λ m2 / (m1 + λ m2) * ((v1 - v2) · d / d · d) d
        v2' = v2 + 2 m1 / (m1 + λ m2) * ((v1 - v2) · d / d · d) d

    d = x1 - x2, the line of centres; λ, the reaction, is 1 in our universe, where
    momentum and kinetic energy are kept and the impulses are a pair (A2.18, A4.3).
    signs: the signs a mass may take, as the universe has A2.2; where they are "either",
    m1 + λ m2 must be surely nonzero, since the formula divides by it.
    """
    m1, m2 = checked_mass(m1, signs), checked_mass(m2, signs)  # A2.2, as the universe has it
    reaction = checked_reaction(reaction)
    _positions(x1, x2)
    d = x1 - x2
    along = (v1 - v2).dot(d) / d.dot(d)  # 1/s
    share = d * along  # m/s
    weight = _weighed(m2, reaction)
    total = checked_total(m1 + weight, "an elastic collision")  # A2.2: m1 + λ m2 surely not 0
    # A2.18, A4.3: m1 (v1' - v1) = -2 λ m1 m2 / (m1 + λ m2) share = -λ m2 (v2' - v2)
    return v1 - share * (2.0 * weight / total), v2 + share * (2.0 * m1 / total)


def stuck(m1, v1, m2, v2, reaction=PAIR, signs=POSITIVE):
    """The one velocity two bodies share after sticking together (A4.7).

        v' = (m1 v1 + λ m2 v2) / (m1 + λ m2)

    With λ = 1, our universe's reaction, it is the total momentum over the total mass,
    and the momentum is kept (A4.3).
    """
    # A2.18, A4.3: m1 (v' - v1) = -λ m2 (v' - v2), the first body's impulse λ times the reaction
    m1, m2 = checked_mass(m1, signs), checked_mass(m2, signs)  # A2.2, as the universe has it
    reaction = checked_reaction(reaction)
    checked_vector(v1, METRE_PER_SECOND, "a velocity")
    checked_vector(v2, METRE_PER_SECOND, "a velocity")
    weight = _weighed(m2, reaction)
    total = checked_total(m1 + weight, "two bodies that stick")  # A2.2: m1 + λ m2 surely not 0
    return (v1 * m1 + v2 * weight) * (1 / total)


def _weighed(m2, reaction):
    """λ m2, and m2 itself where λ is exactly 1, so that our universe's numbers are untouched."""
    if reaction.value == 1.0 and reaction.radius == 0.0:
        return m2
    return m2 * reaction


def _positions(x1, x2):
    """Refuse two positions that are not vectors of lengths on one number of axes."""
    checked_vector(x1, METRE, "a position")
    checked_vector(x2, METRE, "a position")
    if x1.axes != x2.axes:
        raise AxisCountError(f"bodies in {x1.axes} and {x2.axes} axes cannot meet")
