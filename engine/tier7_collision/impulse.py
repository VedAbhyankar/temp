"""The impulse at one contact point, and what it does to the two bodies (A7.5, A7.6).

An impulse j n on body b and -j n on body a, at the point p, changes each body's
velocity and spin. The closing speed u is the speed of b's point relative to a's along the
normal n, below zero while the points approach. It changes by j K, so j = -(1 + e) u / K
turns u into -e u. The range e may take is a parameter: 0 to 1 in our universe, the range a
scene's universe bends it to otherwise (docs/UNIVERSES.md). Derivation:
docs/tier_notes/tier7.md, "The impulse at a point".

Here e is the coefficient of restitution, the ratio of the speed of separation to the speed
of approach, and K is the inverse effective mass at the point (inverse_effective_mass).
"""

from engine.tier0_kinematics_scalar.quantity import DIMENSIONLESS, METRE, Quantity, require
from engine.tier6_rotation.shapes import Disc
from engine.tier7_collision.rounding import up
from engine.tier7_collision.static import StaticBody


def inverse_mass(body):
    """1/m, or zero for a static body (A7.8)."""
    return body.inverse_mass if isinstance(body, StaticBody) else 1.0 / body.mass


def inverse_inertia(body):
    """1/I, or zero for a static body (A7.8)."""
    return body.inverse_inertia if isinstance(body, StaticBody) else 1.0 / body.inertia


OURS = (0.0, 1.0)  # e within 0, the points staying together, and 1, elastic (A7.6)
PUSH_ONLY = -1.0  # below it 1 + e < 0 and the impulse would pull (A7.6)


def checked_range(within):
    """`within`, (lowest, highest), the range e may take, as plain numbers.

    Its lowest is at least -1, so that j = (1 + e) max(-u, 0) / K never pulls (A7.6).
    """
    lowest, highest = within
    if not PUSH_ONLY <= lowest <= highest:  # A7.6: a contact only pushes
        raise ValueError(
            f"restitution's range runs from a lowest of at least -1 up, not {lowest:g} to "
            f"{highest:g}: below -1 a contact would pull (A7.6)"
        )
    return lowest, highest


def checked_restitution(e, within=OURS, bent=""):
    """A coefficient of restitution, a plain number surely within `within` (A7.6).

    within: (lowest, highest), 0 and 1 in our universe
    bent: the words that name a universe's bend of A7.6, for a refusal
    """
    lowest, highest = checked_range(within)
    require(e, DIMENSIONLESS, "a coefficient of restitution")
    if e.lower < lowest or e.upper > highest:  # A7.6
        raise ValueError(
            f"a coefficient of restitution lies within {lowest:g} to {highest:g}{bent}, not "
            f"{e!r} (A7.6)"
        )
    return e


def impulse(closing, k, e, within=OURS):
    """The impulse at one point, nothing where the point separates.

        j = (1 + e) max(-u, 0) / K

    within: the range e may take (A7.5, A7.6)
    """
    checked_restitution(e, within)
    return (1.0 + e) * push(closing) / k


def push(u):
    """max(-u, 0), how fast a point closes, as a range (A7.6).

    A range across zero gives the whole stretch from 0 to -u.lower, so the impulse it makes
    holds the impulse of every closing speed the range allows.
    """
    if u.upper <= 0.0:
        return -u
    if u.lower >= 0.0:
        return 0.0 * u.dimension
    top = -u.lower
    return Quantity(0.5 * top, u.dimension, up(0.5 * top))


def square(q):
    """q^2, its range never below zero.

    The product q * q of a range across zero would reach below zero, which no square does.
    """
    if q.radius == 0.0:
        return q * q
    low, high = q.lower, q.upper
    near = 0.0 if low <= 0.0 <= high else min(abs(low), abs(high))
    far = max(abs(low), abs(high))
    middle = 0.5 * near * near + 0.5 * far * far
    return Quantity(middle, q.dimension * q.dimension, up(up(far * far) - middle))


def lever_arm(body, offset, normal):
    """r x n, the turning effect of a push along n at the offset r (A7.5).

    A disc's contact point lies on the normal through its centre, so its lever arm is
    exactly zero.
    """
    if isinstance(body.shape, Disc):  # A7.5: a push between discs passes through the centre
        return 0.0 * METRE
    return offset.cross(normal)


def inverse_effective_mass(a, b, rn_a, rn_b, reaction=1.0):
    """K, how much the closing speed changes per unit of impulse.

        K = 1/m_a + 1/m_b + (r_a x n)^2 / I_a + (r_b x n)^2 / I_b

    (A7.5). reaction: λ, a plain number, the impulse body a takes as a multiple of the one
    body b takes; 1 in our universe (A4.3). Where a scene's universe bends it, a's share is λ
    times as large: K = 1/m_b + (r_b x n)^2 / I_b + λ (1/m_a + (r_a x n)^2 / I_a).
    """
    if reaction != 1.0:  # A4.3 bent: body a takes λ times the impulse b takes
        second = inverse_mass(b) + inverse_inertia(b) * square(rn_b)
        return second + reaction * (inverse_mass(a) + inverse_inertia(a) * square(rn_a))
    return (
        inverse_mass(a) + inverse_mass(b)
        + inverse_inertia(a) * square(rn_a) + inverse_inertia(b) * square(rn_b)
    )  # fmt: skip
