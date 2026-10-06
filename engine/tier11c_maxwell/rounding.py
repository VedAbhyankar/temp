"""The grid's rounding, bounded by its discrete energy: one proven radius for every value.

The grid holds floats (decision D11). Each half-step rounds each value it writes by at most
gamma_n times the sizes it was made from; the update is a linear map, and in exact
arithmetic the discrete energy W = 1/2 (|E^n|^2 + cB^(n-1/2) . cB^(n+1/2)) is kept (lost,
never gained, in an absorbing layer). For S sqrt(d) < 1, W lies within (1 -+ S sqrt(d))
times the plain energy, so a rounding error carried on by any number of steps grows by at
most kappa = sqrt((1 + S sqrt d) / (1 - S sqrt d)) in the plain norm; at S sqrt(d) = 1 each
mode's growth is at most linear in the steps. The radius is the sum of every half-step's
injection so carried (A11.39). Derivation: docs/tier_notes/tier11c.md, "The grid's rounding".
"""

import math
from fractions import Fraction

UNIT_ROUNDOFF = 2.0**-53
TINY = 2.0**-1074  # the absolute error a product may make where it underflows
LINEAR = 5.25  # a mode's growth per full step at S sqrt(d) = 1: sqrt(18) + 1, rounded up


def gamma(n):
    """gamma_n = n u / (1 - n u), the relative error of n roundings, rounded up (A11.39)."""
    return _up(n * UNIT_ROUNDOFF / (1.0 - n * UNIT_ROUNDOFF))


def _up(x):
    """A float at or above the exact value of a positive x computed in one or two roundings."""
    return math.nextafter(x * (1.0 + 2.0**-50), math.inf)


class GridRounding:
    """The accumulated rounding of a grid, as one radius in V/m on every E and c B (A11.39).

    courant, axes: the grid's S and d, which fix how much an injection can grow."""

    def __init__(self, courant, axes):
        self.courant, self.axes = float(courant), int(axes)
        s2d = Fraction(courant) ** 2 * axes
        self.at_limit = s2d == 1  # S sqrt(d) = 1: the energy no longer bounds every mode
        root = math.sqrt(float(s2d))
        root = math.nextafter(root, math.inf)
        # A half-step's map has norm at most sqrt(1 + |K|^2), |K| <= 2 S sqrt(d)
        self.mid = _up(math.sqrt(_up(1.0 + 4.0 * float(s2d))))
        self.kappa = None if self.at_limit else _up(math.sqrt(_up((1.0 + root) / _down(1.0 - root))))
        self.total = 0.0  # the sum of every injection so far, V/m
        self.weighted = 0.0  # the sum of each injection times the half-steps before it
        self.halves = 0  # half-steps taken
        self.last = 0.0  # the latest half-step's injection

    def largest(self, *groups):
        """The largest size of any value in the given lists of arrays, V/m."""
        found = 0.0
        for group in groups:
            for array in group:
                found = max(found, max(array), -min(array))
        return found

    def injected(self, law, written, largest, kick, layer):
        """Count a half-step's rounding: `written` values each made from sizes at most
        `largest` (with a current's share at most `kick`), through an absorbing layer's
        damping where `layer`. The bound on one value is gamma_n ((1 + 4 S) F + K) (A11.39)."""
        made_from = _up((1.0 + 4.0 * self.courant) * largest + kick)
        each = gamma(7) * made_from if not layer else gamma(20) * _up(3.0 * made_from)
        each = _up(each + 20.0 * TINY)
        norm = _up(math.sqrt(written) * each) if written else (each if kick else 0.0)
        self.halves += 1
        self.last = norm
        self.total = _up(self.total + norm)
        self.weighted = _up(self.weighted + norm * self.halves)

    def added(self, norm):
        """Count rounding made outside a half-step, as painting a curl does: its 2-norm."""
        self.total = _up(self.total + norm)
        self.weighted = _up(self.weighted + norm * self.halves)

    def radius(self):
        """The radius, in V/m, that holds every E and c B value's accumulated rounding.

        Each injection is carried by at most one lone half-step at each end, mid each, and
        between them by whole steps, kappa (or 1 + 5.25 m at the limit, m the steps)."""
        if not self.at_limit:
            return _up(self.mid * self.mid * self.kappa * self.total)
        # sum_k (1 + LINEAR (halves - halves_k) / 2 + LINEAR) injection_k
        spread = _up(self.halves * self.total) - _down(self.weighted)
        reach = _up((1.0 + LINEAR) * self.total + LINEAR * 0.5 * max(spread, 0.0))
        return _up(self.mid * self.mid * reach)

    def restart(self):
        """Nothing to forget: painted values are exact data, and earlier rounding remains."""


def _down(x):
    return math.nextafter(x * (1.0 - 2.0**-50), 0.0)
