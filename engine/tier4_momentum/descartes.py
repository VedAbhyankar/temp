"""Descartes's seven rules of impact, for two bodies on a line (Principia philosophiae, 1644, Part II, arts. 46-52).

Descartes's bodies are size and speed: the quantity of motion of a body is its size times its
speed, a scalar, and its direction is kept apart from it. The scene's mass stands for his size
(A4.16, docs/tier_notes/tier4.md). The rules are stated for two bodies on a line; here a is the
body on the left and b the one on the right, their velocities u_a and u_b signed along the line,
positive to the right, and the pair closing: u_a > u_b. Every rule returns
the two velocities after the collision and the rule's name: "1" to "6", "7i" or "7ii" (art.
52's two cases), or "7i, extended" where the overtaken body is not the larger (beyond art. 52).

Where the seven rules say nothing, this module refuses: two bodies of unequal sizes meeting
head on at unequal speeds (rules 1 to 3 give equal speeds or equal sizes only).

Derivation and the Latin: docs/tier_notes/tier4.md, "Descartes's rules of impact".
"""

import math

RULE_6_REBOUND = 0.75  # rule 6: B rebounds with three quarters of its speed (art. 51)


class NotInTheRules(ValueError):
    """A collision the seven rules do not decide: they give no outcome for it."""


SAME = 1e-3  # two speeds or sizes are equal within a thousandth: the scene's nominal values carry
# the error of its step (A4.9), far larger than rounding; a difference beyond it is a difference


def _same(x, y):
    """Whether two nominal numbers are the rules' 'equal', within SAME of each other."""
    return math.isclose(x, y, rel_tol=SAME, abs_tol=0.0)


def quantity_of_motion(masses, velocities):
    """Descartes's quantity of motion, the scalar sum of size times speed (art. 40): sum m |u|."""
    return sum(m * abs(u) for m, u in zip(masses, velocities))


def momentum(masses, velocities):
    """The vector momentum, sum m u, with each direction kept: what Newton keeps (A4.1)."""
    return sum(m * u for m, u in zip(masses, velocities))


def case(ma, ua, mb, ub):
    """The rule that decides a collision of a (left) and b (right), closing, as its name."""
    return _outcome(ma, ua, mb, ub)[2]


def collide(ma, ua, mb, ub):
    """The two velocities after a collision of a (left) and b (right): (u_a', u_b', rule), the
    outcome Descartes's rules give (A4.16): the bend's law, on the line of centres."""
    return _outcome(ma, ua, mb, ub)


def _outcome(ma, ua, mb, ub):
    if not ua > ub:  # the pair must be closing, a on the left of b
        raise NotInTheRules(f"the bodies are not closing: u_a = {ua} and u_b = {ub}")
    if ua > 0.0 > ub:  # head on (arts. 46 to 48): B and C meet, each moving toward the other
        return _head_on(ma, ua, mb, ub)
    if ub == 0.0 and ua > 0.0:  # b at rest, a moving toward it: B = a, C = b
        return _at_rest(ma, ua, mb)
    if ua == 0.0 and ub < 0.0:  # a at rest, b moving toward it: B = b, C = a
        u_b, u_c, rule = _at_rest(mb, ub, ma)  # B is b, C is a
        return u_c, u_b, rule
    if ua > 0.0 and ub > 0.0 or ua < 0.0 and ub < 0.0:  # both one way: a faster behind b
        return _same_way(ma, ua, mb, ub)
    raise NotInTheRules(f"no rule for u_a = {ua} and u_b = {ub}")


def _head_on(ma, ua, mb, ub):
    """Rules 1 to 3, arts. 46 to 48: a moving right at ua meets b moving left at ub.

    Art. 46 sets B moving from the right to the left and C from the left to the right, and
    arts. 47 and 48 keep that setting ("caeteris positis ut prius"): all three are head on.
    """
    if _same(ua, -ub):
        if _same(ma, mb):  # rule 1, art. 46: both rebound with their own speeds
            return ub, ua, "1"
        if ma > mb:  # rule 2, art. 47: the smaller alone rebounds; both on at that speed, B's way
            return ua, ua, "2"
        return ub, ub, "2"
    if _same(ma, mb):  # rule 3, art. 48: half the excess of speed passes from B to C, and
        common = 0.5 * (ua - ub)  # both go on in B's direction at the mean of the two speeds
        if ua > -ub:  # a is the faster, B: both go on to the right
            return common, common, "3"
        return -common, -common, "3"
    raise NotInTheRules(
        f"head on at unequal speeds {ua} and {-ub} and unequal sizes {ma} and {mb}: "
        "the rules give no outcome"
    )


def _at_rest(mb, ub, mc):
    """Rules 4 to 6: the moving body B of size mb and speed ub meets C of size mc at rest.

    Returns (u of B, u of C, rule); the caller maps them onto a and b.
    """
    if mc > mb:  # rule 4, art. 49: B rebounds, C does not move, whatever B's speed
        return -ub, 0.0, "4"
    if mc < mb:  # rule 5, art. 50: both move on together, the quantity of motion shared
        common = mb * ub / (mb + mc)
        return common, common, "5"
    return -RULE_6_REBOUND * ub, (1.0 - RULE_6_REBOUND) * ub, "6"  # rule 6, art. 51


def _same_way(ma, ua, mb, ub):
    """Rule 7, art. 52: both one way, the faster B behind C, catching it.

    The text states the rule for C larger than B. B's speed to C's is compared with C's size
    to B's. Above: both move on at one speed, size times speed kept (7i). Otherwise B rebounds
    with all its motion and C goes on (7ii): the example's "non duplo celerius" against "magis
    quam duplo" puts a ratio of exactly two with the rebound. Where C is not the larger, the
    text says nothing; the scene takes rule 5's reading, that a body no larger than the one
    behind it is carried along, which is the same common speed ("7i, extended").
    """
    if abs(ua) > abs(ub):  # the faster is a: it is behind b and catches it
        (mB, uB), (mC, uC), b_is_B = (ma, ua), (mb, ub), False
    else:  # the faster is b, moving left, behind a and catching it
        (mB, uB), (mC, uC), b_is_B = (mb, ub), (ma, ua), True
    ratio, size_ratio = uB / uC, mC / mB
    common = (mB * uB + mC * uC) / (mB + mC)
    if not mC > mB or _same(mC, mB):  # beyond art. 52: C no larger than B
        uB2, uC2, rule = common, common, "7i, extended"
    elif ratio > size_ratio and not _same(ratio, size_ratio):  # 7i, art. 52: both on at one speed
        uB2, uC2, rule = common, common, "7i"
    else:  # 7ii, art. 52: B rebounds with all its motion; the tie with it ("non duplo celerius")
        uB2, uC2, rule = -uB, uC, "7ii"
    if b_is_B:
        return uC2, uB2, rule
    return uB2, uC2, rule
