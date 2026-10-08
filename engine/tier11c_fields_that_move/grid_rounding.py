"""The grid's rounding, bounded through its discrete energy: one proven radius for every value.

The grid holds floats (decision D11). Each half-step rounds each value it writes by at most
gamma_n times the sizes it was made from. The scheme is linear, so an error made at one
half-step is carried by the scheme itself, sources aside, and the errors of all half-steps
add. Two ways of carrying are proven, by the Courant number S on d axes:

- S sqrt(d) < 1. The discrete energy W = 1/2 (|E^n|^2 + c B^(n-1/2) . c B^(n+1/2)) is kept
  in vacuum and between walls. Written in one pair of values, W = 1/2 (|E^n|^2 + |c B^(n+1/2)|^2
  + S c B^(n+1/2) . C E^n), it is only lost in an absorbing layer of electric and magnetic
  loss (YeeGrid._absorbing_layer); it lies within (1 -+ S sqrt d) times the plain energy
  1/2 (|E|^2 + |c B|^2). An
  error's plain norm therefore grows by at most kappa = sqrt((1 + S sqrt d)/(1 - S sqrt d))
  = (1 + S sqrt d)/sqrt(1 - S^2 d) over any number of whole steps, and by at most
  1 + 2 S sqrt(d) across a lone half-step (the norm of the identity plus S times a discrete curl of norm at most 2 sqrt(d)).
- S sqrt(d) = 1, which only a line at S = 1 reaches exactly. The scheme is then the discrete
  d'Alembert solution: a unit error in one value spreads to values of size at most 1, and a
  value after m whole steps gathers the errors of at most 2 (2 m + 3) places.

The first way bounds the 2-norm over the grid, the second each value; either bounds every
value's error. A source's kick adds its own rounding, and the measured constant's share: the
kick is (dt / eps0) J with eps0 known to a relative radius (A11.33). Derivation:
docs/tier_notes/tier11c.md, "The grid's rounding".
"""

import math

UNIT_ROUNDOFF = 2.0**-53
TINY = 2.0**-1074  # the absolute error a product may make where it underflows


def courant_against_limit(courant, axes):
    """-1, 0 or 1 as S^2 d is below, at or above 1, judged exactly on the float S = n / m:
    n^2 d against m^2, in integers (A11.36)."""
    n, m = float(courant).as_integer_ratio()
    left, right = n * n * int(axes), m * m
    return (left > right) - (left < right)


def courant_bounds(courant, axes):
    """(S sqrt(d) rounded up, 1 - S^2 d rounded down), each from the exact value of the float
    S = n / m (A11.36, A11.39). S^2 d = n^2 d / m^2 and 1 - S^2 d = (m^2 - n^2 d) / m^2 are
    ratios of integers; Python divides two integers to the nearest float, and a float
    rounded to nearest lies within one unit of its last place of the exact value, so one
    step outward bounds it. The gap is exact in sign: it is positive for every float S below
    the limit, however close, where 1 - S sqrt(d) computed in floats may round to zero or
    below it."""
    n, m = float(courant).as_integer_ratio()
    square = math.nextafter(n * n * int(axes) / (m * m), math.inf)  # S^2 d, rounded up
    root = math.nextafter(math.sqrt(square), math.inf)  # S sqrt(d), rounded up
    gap = math.nextafter((m * m - n * n * int(axes)) / (m * m), -math.inf)  # 1 - S^2 d, down
    return root, gap


def gamma(n):
    """gamma_n = n u / (1 - n u), the relative error of n roundings, rounded up (A11.39)."""
    return _up(n * UNIT_ROUNDOFF / (1.0 - n * UNIT_ROUNDOFF))


def _up(x):
    """A float at or above the exact value of a positive x computed in one or two roundings."""
    return math.nextafter(x * (1.0 + 2.0**-50), math.inf)


def _down(x):
    return math.nextafter(x * (1.0 - 2.0**-50), 0.0)


class GridRounding:
    """The accumulated rounding of a grid, as one radius in V/m on every E and c B (A11.39).

    courant, axes: the grid's S and d, which fix how an error is carried.
    kick_share: the relative radius of each source kick's true value about its float, from
    the measured constant eps0 (A11.33). A field made by sources alone is proportional to
    1 / eps0, and takes that share as a part of its value; a field both painted and driven
    takes it here, each kick's share carried as an error.
    bounded: False where a universe bends A11.36; past the limit the radius is infinite."""

    def __init__(self, courant, axes, kick_share=0.0, bounded=True):
        self.courant, self.axes, self.kick_share = float(courant), int(axes), float(kick_share)
        against = courant_against_limit(courant, axes)
        if against > 0 and bounded:  # A11.36: past the limit no energy bounds the rounding
            raise ValueError(f"S = {courant} on {axes} axes is past 1/sqrt({axes}) (A11.36)")
        self.past_limit = against > 0  # A11.36 bent: the radius is infinite
        self.at_limit = against == 0  # S sqrt(d) = 1 exactly
        root, gap = courant_bounds(courant, axes)  # S sqrt(d) up, 1 - S^2 d down, exact sign
        gap = max(gap, TINY)  # A11.36 bent: past the limit the gap is negative, kappa unused
        self.half = _up(1.0 + 2.0 * root)  # a lone half-step's norm, at most 1 + 2 S sqrt(d)
        # A11.39: kappa = sqrt((1 + r)/(1 - r)) = (1 + r)/sqrt(1 - r^2), r = S sqrt(d); its
        # divisor comes from the exact gap 1 - S^2 d, positive for every S below the limit.
        self.kappa = (
            None
            if self.at_limit
            else _up((1.0 + root) / math.nextafter(math.sqrt(gap), 0.0))  # two roundings, up
        )
        self.norms = 0.0  # S sqrt(d) < 1: the sum of each half-step's error, its 2-norm
        self.each = 0.0  # S sqrt(d) = 1: the sum of each half-step's error, its largest value
        self.weighted = 0.0  # the same, each times the half-steps taken before it
        self.share_norms = self.share_each = self.share_weighted = 0.0  # eps0's, the same
        self.halves = 0  # half-steps taken
        self.last = 0.0  # the latest half-step's error, its 2-norm

    @staticmethod
    def largest(*groups):
        """The largest size of any value in the given lists of arrays, V/m."""
        found = 0.0
        for group in groups:
            for array in group:
                found = max(found, max(array), -min(array))
        return found

    def injected(self, written, largest, kicks=(), layer=False):
        """Count a half-step's rounding (A11.39): `written` values, each made from sizes at
        most `largest`; the source's kicks, each adding its own rounding; an absorbing
        layer's three more operations where `layer`. eps0's share of the kicks is counted
        apart (A11.33).

        A value x + S (a - b) + S (c - d) is rounded at most six times, so its error is at
        most gamma_7 (1 + 4 S) times the largest size, and a layer's damping triples the
        count of operations."""
        made_from = _up((1.0 + 4.0 * self.courant) * largest)
        biggest = max((abs(k) for k in kicks), default=0.0)
        made_from = _up(made_from + biggest)
        each = gamma(7) * made_from if not layer else gamma(21) * _up(3.0 * made_from)
        each = _up(each + 20.0 * TINY)
        norm = _up(math.sqrt(written) * each) if written or kicks else 0.0
        self._count(norm, each if written or kicks else 0.0)
        share = _up(self.kick_share * math.sqrt(math.fsum(k * k for k in kicks)))
        self.share_norms = _up(self.share_norms + share)
        self.share_each = _up(self.share_each + self.kick_share * biggest)
        self.share_weighted = _down(self.share_weighted + self.kick_share * biggest * self.halves)

    def added(self, values, each):
        """Count rounding made outside a half-step, as painting a curl does: `values` values,
        each in error by at most `each` (V/m)."""
        self._count(_up(math.sqrt(values) * each), each, step=False)

    def _count(self, norm, each, step=True):
        if step:
            self.halves += 1
            self.last = norm
        self.norms = _up(self.norms + norm)
        self.each = _up(self.each + each)
        self.weighted = _down(self.weighted + each * self.halves) if each else self.weighted

    def radius(self, shared=False):
        """The radius, in V/m, that holds every E and c B value's accumulated rounding, and
        where `shared` eps0's share of the kicks too (A11.33).

        S sqrt(d) < 1: each error is carried by a lone half-step at each end and whole steps
        between, half^2 kappa times its 2-norm. S sqrt(d) = 1: an error made m whole steps
        ago reaches a value from at most 2 (2 m + 3) places, each at most its largest value;
        m is at most (halves now - halves then) / 2 + 1, so the radius is the sum of
        (2 (halves now - halves then) + 10) times each error (A11.37)."""
        if self.past_limit:  # A11.36 bent: some wave grows, so no error stays bounded
            return math.inf
        norms, each = self.norms, self.each
        weighted = self.weighted
        if shared:
            norms, each = _up(norms + self.share_norms), _up(each + self.share_each)
            weighted = _down(weighted + self.share_weighted)
        if not self.at_limit:
            return _up(self.half * self.half * self.kappa * norms)
        spread = max(_up(self.halves * each) - weighted, 0.0)
        return _up(_up(2.0 * spread) + _up(10.0 * each))
