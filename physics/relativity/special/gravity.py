"""Gravity whose change travels at c: Newton's pull aimed at the source's retarded place.

Newton's gravitation acts at once (A5.1): move the Sun and the Earth's pull turns in the same
instant, a signal at infinite speed, which relativity forbids (A13.4). Here a body at `here`
at the moment `now` is pulled by a source toward the place the source had at its retarded
moment t_r, the moment from which news at c reaches `here` now:

    c (now - t_r) = |here - x_s(t_r)|.                                               (1)

The gap g(t) = c (now - t) - |here - x_s(t)| falls as t rises, with slope at most
-(c - |v_s|) < 0 for a source slower than light (A13.4): the triangle inequality gives
| |here - x_s(t + h)| - |here - x_s(t)| | <= |v_s| h. So (1) has one root; at t = now the gap
is -|here - x_s(now)| < 0, and going back far enough it is surely positive. Bisection keeps a
moment where g is surely positive and one where it is surely negative, so the root lies
between them, a proven range (A13.30).

The pull itself is G M m / r^2 toward the retarded place, r the retarded distance. For a source
at rest before and after a move, this field and general relativity's weak field agree once the
news has passed: both are Newton's field of the source at its new place. For a source in
uniform motion they differ at first order in v/c: general relativity aims the pull at the
source's place extrapolated from its retarded state, the aberration cancelling (Carlip 2000);
this pull keeps the aberration, a what if declared wherever it is read (A13.30, D13.16).

Derivation: docs/notes/tier_notes/tier13b.md, "Gravity at the speed of light".
"""

TIER = (13, "b")  # the tier that introduced this module

from mathematics.core.quantity import SECOND, Quantity, between

HALVINGS = 60  # bisections of the retarded moment's bracket
REACH = 64  # doublings of the look back before the bracket is refused


def light_delay(distance, c):
    """The time light takes to cross `distance`: d / c, 499.005 s for one astronomical unit."""
    return distance / c


def _sign(gap):
    """+1 or -1 where the gap's range is surely of one sign, 0 where it holds zero."""
    if gap.lower > 0.0:
        return 1
    if gap.upper < 0.0:
        return -1
    return 0


def _narrow(gap, sure, unsure, sign):
    """The moment nearest `unsure` where the gap still surely has `sign`, from `sure`."""
    for _ in range(HALVINGS):
        mid = sure + 0.5 * (unsure - sure)
        if not min(sure, unsure) < mid < max(sure, unsure):
            break
        if _sign(gap(mid)) == sign:
            sure = mid
        else:
            unsure = mid
    return sure


def retarded_moment(place_at, here, now, c):
    """The source's retarded moment t_r for a body at `here` at `now`, a proven range: the
    root of (1). `place_at(t)` gives the source's place at a moment t (a Quantity in seconds),
    before the scene's start too. Raises ValueError where no bracket is found: a source at
    `here` itself, or one not slower than light (A13.30)."""

    def gap(t):
        moment = Quantity(t, SECOND)
        return c * (now - moment) - (here - place_at(moment)).magnitude()

    hi = now.value
    if _sign(gap(hi)) != -1:  # A13.30: the source surely apart from the body now
        raise ValueError(
            "the source's place is not surely apart from the body's now: no retarded moment "
            "(A13.30)"
        )
    reach = 2.0 * (here - place_at(now)).magnitude().upper / c.value
    lo = hi - reach
    for _ in range(REACH):
        if _sign(gap(lo)) == 1:
            break
        reach *= 2.0
        lo = hi - reach
    else:  # A13.30: news at c never left a source that keeps up with it
        raise ValueError("no retarded moment found: the source is not slower than light (A13.30)")
    for _ in range(HALVINGS):
        mid = lo + 0.5 * (hi - lo)
        if not lo < mid < hi:
            break
        s = _sign(gap(mid))
        if s == 1:
            lo = mid
        elif s == -1:
            hi = mid
        else:  # the root's own neighbourhood: each side narrowed to its last sure moment
            lo, hi = _narrow(gap, lo, mid, 1), _narrow(gap, hi, mid, -1)
            break
    return between(Quantity(lo, SECOND), Quantity(hi, SECOND))


def retarded_pull(g, source_mass, mass, here, there):
    """G M m / r^2 on the body at `here`, toward the source's retarded place `there`, as a
    vector: (G M m / r^3) (there - here). Refused where r's range reaches zero (A13.30)."""
    toward = there - here
    r = toward.magnitude()
    if r.lower <= 0.0:  # A13.30: a pull needs the retarded place surely apart from the body
        raise ValueError(f"the retarded distance {r} is not surely above zero (A13.30)")
    return (g * source_mass * mass / (r * r * r)) * toward
