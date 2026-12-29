"""Two point masses colliding, worked in closed form with no numerical method (spec, Tier 4).

A body is a point with a mass, and a radius that says only whether two bodies touch
(A4.4). Bodies that touch while closing collide in an instant, along the line through
their centres (A4.5). An elastic collision keeps momentum and kinetic energy (A4.6).
Bodies that stick keep momentum and lose kinetic energy (A4.7).

The reaction, the impulse the first body takes as a multiple of the one it gives, is 1 in
our universe (A4.3); a universe may bend it (docs/notes/UNIVERSES.md).

Derivation: docs/notes/tier_notes/tier4.md, "When two bodies collide" and the two sections after.
"""

TIER = (4, "")  # the tier that introduced this module

from mathematics.core.quantity import DIMENSIONLESS, METRE, METRE_PER_SECOND, Quantity, require
from mathematics.geometry.vector import AxisCountError, Vector
from physics.dynamics.closed_form import POSITIVE, checked_mass, checked_total, checked_vector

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


SURELY = "surely"
SURELY_NOT = "surely not"
UNDECIDED = "undecided"


def within(distance, reach):
    """Whether a distance is no more than a reach, decided on their ranges (A4.4, audit D7).

    "surely" where the distance's upper end is at most the reach's lower end, "surely not"
    where its lower end is above the reach's upper end, and "undecided" between: a contact
    the ranges leave open is not decided on the nominal values (owner notes 78 and 89)."""
    if distance.upper <= reach.lower:
        return SURELY
    if distance.lower > reach.upper:
        return SURELY_NOT
    return UNDECIDED


def touching(x1, r1, x2, r2):
    """Whether two bodies' centres are no farther apart than the sum of their radii (A4.4).

        |x1 - x2| <= r1 + r2

    The distance and the reach are ranges (Tier 1's magnitude, with each radius's range), and
    the answer is "surely", "surely not" or "undecided" by `within`."""
    _positions(x1, x2)
    reach = require(r1, METRE, "a radius") + require(r2, METRE, "a radius")
    return within((x1 - x2).magnitude(), reach)


def closing(x1, v1, x2, v2):
    """Whether two bodies are drawing nearer (A4.5): "surely" where the range of

        (v1 - v2) · (x1 - x2)

    lies below zero, "surely not" where it lies at or above zero, else "undecided".
    Touching bodies that are parting do not collide."""
    _positions(x1, x2)
    checked_vector(v1, METRE_PER_SECOND, "a velocity")
    checked_vector(v2, METRE_PER_SECOND, "a velocity")
    rate = (v1 - v2).dot(x1 - x2)
    if rate.upper < 0.0:
        return SURELY
    if rate.lower >= 0.0:
        return SURELY_NOT
    return UNDECIDED


def line_of_centres(x1, x2):
    """n = d / |d|, d = x1 - x2, with a range holding every direction the places allow (A4.5).

    Re-opening 4: the range of d enters once, through the angle the line may turn.
    With d0 the nominal line, n0 = d0 / |d0| and r_i each component's reach, every d the
    ranges allow is d0 + D with |D_i| <= r_i. Split D along n0 and across it:

        a = D · n0,            |a| <= R = Σ |n0_i| r_i
        D⊥ = D - a n0,         |D⊥_j| <= P_j = (1 - n0_j²) r_j + |n0_j| Σ_{i≠j} |n0_i| r_i

    so d = (|d0| + a) n0 + D⊥ with |d0| + a >= |d0| - R > 0, and the line turns by an angle
    θ < 90° with tan θ = |D⊥| / (|d0| + a) <= s = √(Σ P_j²) / (|d0| - R). Then

        n_i - n0_i = (cos θ - 1) n0_i + D⊥_i / |d|
        |n_i - n0_i| <= (s² / 2) |n0_i| + P_i / (|d0| - R)

    since 1 - cos θ = 1 - 1/√(1 + tan² θ) <= tan² θ / 2 and |d| >= |d0| - R. A reach along
    the line enters only through |d0| - R; the bound's arithmetic is the quantities', each
    step rounded outward (A0.8). Where |d0| - R may be zero or less the centres may
    coincide, and n may be any unit vector: each component 0 ± 1, and the run goes on.
    Derivation: docs/notes/tier_notes/tier4.md, re-opening 4.
    """
    _positions(x1, x2)
    return unit_along(x1 - x2)


def unit_along(d):
    """The unit vector along a separation d, its range holding every direction the separation's
    ranges allow (A4.5, the derivation of line_of_centres; docs/notes/tier_notes/tier4.md, re-opening 4)."""
    centre = d.nominal()
    size = centre.magnitude()
    if size.lower <= 0.0:  # A4.5: the centres may coincide, and the line may point anywhere
        return _any_direction(d.axes)
    n0 = centre * (1 / size)
    reaches = [Quantity(c.radius, METRE) for c in d]
    sizes = [abs(c) for c in n0]
    along = _sum(a * r for a, r in zip(sizes, reaches))  # R
    room = size - along  # |d0| - R
    if room.lower <= 0.0:  # A4.5: the centres may coincide, and the line may point anywhere
        return _any_direction(d.axes)
    across = Vector(
        *(
            (1 - sizes[j] * sizes[j]) * reaches[j]
            + sizes[j] * _sum(sizes[i] * reaches[i] for i in range(len(sizes)) if i != j)
            for j in range(len(sizes))
        )
    )  # the P_j
    turn = across.magnitude() / room  # s, a bound on tan θ
    bounds = Vector(*(0.5 * turn * turn * a + p / room for a, p in zip(sizes, across)))
    return n0.widened_by(bounds)


def elastic(m1, x1, v1, m2, x2, v2, reaction=PAIR, signs=POSITIVE):
    """The two velocities after an elastic collision of two point masses (A4.5, A4.6).

        v1' = v1 - 2 λ m2 / (m1 + λ m2) ((v1 - v2) · n) n
        v2' = v2 + 2 m1 / (m1 + λ m2) ((v1 - v2) · n) n

    n = d / |d|, d = x1 - x2, the unit normal along the line of centres, made once with its
    range (line_of_centres); λ, the reaction, is 1 in our universe, where momentum and
    kinetic energy are kept and the impulses are a pair (A2.18, A4.3).
    signs: the signs a mass may take, as the universe has A2.2; where they are "either",
    m1 + λ m2 must be surely nonzero, since the formula divides by it.
    """
    m1, m2 = checked_mass(m1, signs), checked_mass(m2, signs)  # A2.2, as the universe has it
    reaction = checked_reaction(reaction)
    share = closing_share(x1 - x2, v1 - v2)  # A4.5: the velocities change along the line alone
    weight = _weighed(m2, reaction)
    total = checked_total(m1 + weight, "an elastic collision")  # A2.2: m1 + λ m2 surely not 0
    if weight.lower > 0.0 or weight.upper < 0.0:  # A4.3: λ m2 surely nonzero, each mass once
        # 2w/(m1 + w) = 2/(1 + m1/w) and 2 m1/(m1 + w) = 2/(1 + w/m1) (audit section 4.3)
        return v1 - (2.0 / (1.0 + m1 / weight)) * share, v2 + (2.0 / (1.0 + weight / m1)) * share
    # A2.18, A4.3: m1 (v1' - v1) = -2 λ m1 m2 / (m1 + λ m2) share = -λ m2 (v2' - v2)
    return v1 - (2.0 * weight / total) * share, v2 + (2.0 * m1 / total) * share


def closing_share(d, u):
    """(u · n) n, the part of a relative velocity u along the line of a separation d (A4.5):
    the velocity change of an elastic collision is a multiple of it (`elastic`, and the
    contact's model of audit section 4.4)."""
    normal = unit_along(d)
    return u.dot(normal) * normal


def step_end_velocities(kind, m1, m2, reaction, d, v1, v2, w, tau, signs=POSITIVE):
    """The two velocities at the step's end after a contact, taken at the contact moment
    τ before the step's end, with each body's pull w = a1 - a2 (audit section 4.4).

        u = v1 - v2,  u_c = u - τ w,  d_c = d - τ u + (τ²/2) w,  k = (u_c · n_c) n_c
        elastic:  v1' = v1 - c1 k,  v2' = v2 + c2 k,  c1 = 2λm2/(m1+λm2),  c2 = 2m1/(m1+λm2)
        sticking: v1' = v2 + f u + (1 - f) τ w,  v2' = v2 + f u - f τ w,  f = m1/(m1+λm2)

    The pull over the step cancels from each body's own velocity, so these are the velocities
    at the step's end. `tau` is a quantity (its range [0, T] holds the contact moment)."""
    m1, m2 = checked_mass(m1, signs), checked_mass(m2, signs)  # A2.2, as the universe has it
    reaction = checked_reaction(reaction)
    weight = _weighed(m2, reaction)
    total = checked_total(m1 + weight, "a contact")  # A2.2: m1 + λ m2 surely not 0
    u = v1 - v2
    u_c = u - tau * w
    d_c = d - tau * u + (tau * tau * 0.5) * w
    if kind == "elastic":
        k = closing_share(d_c, u_c)
        return v1 - (2.0 * weight / total) * k, v2 + (2.0 * m1 / total) * k
    share = (m1 / total) * u  # f u
    return v2 + share + ((1.0 - m1 / total) * tau) * w, v2 + share - ((m1 / total) * tau) * w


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
    if weight.lower > 0.0 or weight.upper < 0.0:  # A4.3: λ m2 surely nonzero, each mass once
        # v' = v2 + (v1 - v2) / (1 + λ m2 / m1), since (m1 v1 + w v2)/(m1 + w) - v2 = m1 (v1 - v2)/(m1 + w)
        return v2 + (v1 - v2) * (1 / (1.0 + weight / m1))
    return (v1 * m1 + v2 * weight) * (1 / total)


def _weighed(m2, reaction):
    """λ m2, and m2 itself where λ is exactly 1, so that our universe's numbers are untouched."""
    if reaction.value == 1.0 and reaction.radius == 0.0:
        return m2
    return m2 * reaction


def _any_direction(axes):
    """Every unit vector's components lie within -1 and 1: each component 0 ± 1 (A4.5).

    It is the line of centres where the centres may coincide. The run goes on, and the
    width of the velocities after the collision shows that the line was not known.
    """
    return Vector(*(Quantity(0.0, DIMENSIONLESS, 1.0) for _ in range(axes)))


def _sum(terms):
    """The sum of lengths, in order; exactly 0 m where there are none."""
    total = Quantity(0.0, METRE)
    for term in terms:
        total = total + term
    return total


def _positions(x1, x2):
    """Refuse two positions that are not vectors of lengths on one number of axes."""
    checked_vector(x1, METRE, "a position")
    checked_vector(x2, METRE, "a position")
    if x1.axes != x2.axes:
        raise AxisCountError(f"bodies in {x1.axes} and {x2.axes} axes cannot meet")
