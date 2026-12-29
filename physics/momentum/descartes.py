"""Descartes's seven rules of impact, for two bodies on a line (Principia philosophiae, 1644, Part II, arts. 46-52).

Descartes's bodies are size and speed: the quantity of motion of a body is its size times its
speed, a scalar, and its direction is kept apart from it. The scene's mass stands for his size
(A4.16, docs/notes/tier_notes/tier4.md). The rules are stated for two bodies on a line; here a is the
body on the left and b the one on the right, their velocities u_a and u_b signed along the line,
positive to the right, and the pair closing: u_a > u_b. Every rule returns the two velocities
after the collision, as quantities, and the rule's name: "1" to "6", "7i" or "7ii" (art. 52's
two cases), or "7i, extended" where the overtaken body is not the larger (beyond art. 52).

The rules' "equal" and "greater" are decided on the ranges of the quantities, against a least
count the scene states with its unit (owner notes, item 79): two speeds (or two sizes) are equal
where their difference is at most the least count, unequal where it is above it, and where the
ranges leave that open the rules say nothing and `Undecided` is raised. A sign is decided the
same way: a speed is surely positive, surely negative, or undecided.

Where the seven rules say nothing, this module refuses: two bodies of unequal sizes meeting
head on at unequal speeds (rules 1 to 3 give equal speeds or equal sizes only).

Derivation and the Latin: docs/notes/tier_notes/tier4.md, "Descartes's rules of impact".
"""

TIER = (4, "")  # the tier that introduced this module

from mathematics.core.enforcement import enforce
from mathematics.core.quantity import Quantity

RULE_6_REBOUND = 0.75  # rule 6: B rebounds with three quarters of its speed (art. 51)


class NotInTheRules(ValueError):
    """A collision the seven rules do not decide: they give no outcome for it."""


class Undecided(NotInTheRules):
    """The ranges leave a comparison open, so no rule is chosen; the least count or the
    ranges of the inputs must be narrowed first (owner notes, item 79)."""


def _above(q):
    """Whether a quantity is surely above zero; undecided where its range straddles zero."""
    if q.lower > 0.0:
        return True
    if q.upper <= 0.0:
        return False
    raise Undecided(f"{q} may be zero or of either sign: no rule is chosen")


def _equal(x, y, least):
    """Whether two quantities are equal within the least count (item 79), on their ranges:
    their difference at most `least`, the least count's own end. Undecided where the ranges
    of the difference reach both sides of it."""
    gap = abs(x - y)
    if gap.upper <= least.upper:
        return True
    if gap.lower > least.upper:
        return False
    raise Undecided(f"{x} and {y} may or may not differ by the least count {least}")


def _total(terms):
    """The sum of quantities, in order; the first term sets the dimension."""
    total = terms[0]
    for term in terms[1:]:
        total = total + term
    return total


def quantity_of_motion(masses, velocities):
    """Descartes's quantity of motion, the scalar sum of size times speed (art. 40): sum m |u|."""
    return _total([m * abs(u) for m, u in zip(masses, velocities)])


def momentum(masses, velocities):
    """The vector momentum, sum m u, with each direction kept: what Newton keeps (A4.1)."""
    return _total([m * u for m, u in zip(masses, velocities)])


def case(ma, ua, mb, ub, least_speed, least_size):
    """The rule that decides a collision of a (left) and b (right), closing, as its name."""
    return _outcome(ma, ua, mb, ub, least_speed, least_size)[2]


def collide(ma, ua, mb, ub, least_speed, least_size):
    """The two velocities after a collision of a (left) and b (right): (u_a', u_b', rule), the
    outcome Descartes's rules give (A4.16): the bend's law, on the line of centres.

    Masses are quantities in kilograms, speeds quantities in metres per second; least_speed
    and least_size are the scene's least counts for "equal" (item 79), in those units."""
    return _outcome(ma, ua, mb, ub, least_speed, least_size)


def _outcome(ma, ua, mb, ub, least_speed, least_size):
    # A4.16: the pair must be closing, a on the left of b; the rules give no outcome otherwise
    enforce("A4.16", _above(ua - ub), f"the bodies are not closing: u_a = {ua} and u_b = {ub}", NotInTheRules)
    zero = Quantity(0.0, ub.dimension)
    if _equal(ub, zero, least_speed) and _above(ua):  # b at rest, a moving toward it: B = a
        return _at_rest(ma, ua, mb, least_size)
    if _equal(ua, zero, least_speed) and _above(-ub):  # a at rest, b moving toward it: B = b
        u_b, u_c, rule = _at_rest(mb, ub, ma, least_size)
        return u_c, u_b, rule
    if _above(ua) and _above(-ub):  # head on (arts. 46 to 48): B and C meet, each toward the other
        return _head_on(ma, ua, mb, ub, least_speed, least_size)
    if (_above(ua) and _above(ub)) or (_above(-ua) and _above(-ub)):  # both one way (art. 52)
        return _same_way(ma, ua, mb, ub, least_speed, least_size)
    enforce("A4.16", False, f"no rule for u_a = {ua} and u_b = {ub}", NotInTheRules)  # no outcome


def _head_on(ma, ua, mb, ub, least_speed, least_size):
    """Rules 1 to 3, arts. 46 to 48: a moving right at ua meets b moving left at ub.

    Art. 46 sets B moving from the right to the left and C from the left to the right, and
    arts. 47 and 48 keep that setting ("caeteris positis ut prius"): all three are head on.
    """
    if _equal(ua, -ub, least_speed):
        if _equal(ma, mb, least_size):  # rule 1, art. 46: both rebound with their own speeds
            return ub, ua, "1"
        if _above(ma - mb):  # rule 2, art. 47: the smaller alone rebounds; both on at that speed
            return ua, ua, "2"
        return ub, ub, "2"
    if _equal(ma, mb, least_size):  # rule 3, art. 48: half the excess of speed passes from B to C
        common = (ua - ub) * 0.5  # and both go on in B's direction at the mean of the two speeds
        if _above(ua + ub):  # a is the faster, B: both go on to the right
            return common, common, "3"
        return -common, -common, "3"
    enforce("A4.16", False,  # the rules give no outcome
            f"head on at unequal speeds {ua} and {-ub} and unequal sizes {ma} and {mb}: "
            "the rules give no outcome", NotInTheRules)  # fmt: skip


def _at_rest(mb, ub, mc, least_size):
    """Rules 4 to 6: the moving body B of size mb and speed ub meets C of size mc at rest.

    Returns (u of B, u of C, rule); the caller maps them onto a and b.
    """
    if _equal(mb, mc, least_size):  # rule 6, art. 51: the rebound with three quarters of the speed
        return -RULE_6_REBOUND * ub, (1.0 - RULE_6_REBOUND) * ub, "6"
    if _above(mc - mb):  # rule 4, art. 49: B rebounds, C does not move, whatever B's speed
        return -ub, Quantity(0.0, ub.dimension), "4"
    common = (mb * ub) * (1 / (mb + mc))  # rule 5, art. 50: both move on together, the quantity
    return common, common, "5"  # of motion shared


def _same_way(ma, ua, mb, ub, least_speed, least_size):
    """Rule 7, art. 52: both one way, the faster B behind C, catching it.

    The text states the rule for C larger than B. B's speed to C's is compared with C's size
    to B's. Above: both move on at one speed, size times speed kept (7i). Otherwise B rebounds
    with all its motion and C goes on (7ii): the example's "non duplo celerius" against "magis
    quam duplo" puts a ratio of exactly two with the rebound. Where C is not the larger, the
    text says nothing; the scene takes rule 5's reading, that a body no larger than the one
    behind it is carried along, which is the same common speed ("7i, extended").
    """
    if _above(abs(ua) - abs(ub)):  # the faster is a: it is behind b and catches it
        (mB, uB), (mC, uC), b_is_B = (ma, ua), (mb, ub), False
    else:  # the faster is b, moving left, behind a and catching it
        (mB, uB), (mC, uC), b_is_B = (mb, ub), (ma, ua), True
    ratio = uB * (1 / uC)  # dimensionless: B's speed to C's
    size_ratio = mC * (1 / mB)  # dimensionless: C's size to B's
    common = (mB * uB + mC * uC) * (1 / (mB + mC))
    # The ratios' tie (item 79): a ratio p/q of two figures each known to a least count d moves by
    # at most (d/|q|)(1 + |p/q|) to first order, so two ratios are equal within the sum of the
    # speed ratio's and the size ratio's counts, both derived from the scene's least counts.
    tie = (least_speed * (1 / abs(uC)) * (1 + abs(ratio))
           + least_size * (1 / mB) * (1 + size_ratio))  # fmt: skip
    if _equal(mC, mB, least_size) or not _above(mC - mB):  # beyond art. 52: C no larger than B
        uB2, uC2, rule = common, common, "7i, extended"
    elif _equal(ratio, size_ratio, tie):  # 7ii, art. 52: the tie, "non duplo celerius"
        uB2, uC2, rule = -uB, uC, "7ii"
    elif _above(ratio - size_ratio):  # 7i, art. 52: the ratio of speeds above the sizes'
        uB2, uC2, rule = common, common, "7i"
    else:  # 7ii, art. 52: B rebounds with all its motion
        uB2, uC2, rule = -uB, uC, "7ii"
    if b_is_B:
        return uC2, uB2, rule
    return uB2, uC2, rule
