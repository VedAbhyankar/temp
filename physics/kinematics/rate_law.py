"""A velocity given by place: the rate law v = k x, stepped by forward Euler.

Sagredo's rule in Galileo's Two New Sciences makes the speed of a falling body
proportional to the distance it has fallen. Its exact motion is x(t) = x0 e^(k t),
so a body that starts at x = 0 stays there.

Derivation: docs/notes/tier_notes/tier0.md, "A speed in proportion to the distance".
"""

TIER = (0, "")  # the tier that introduced this module

import math

from mathematics.enforcement import INPUT, decide, enforce
from mathematics.quantity import DIMENSIONLESS, METRE, SECOND, Quantity, require

PER_SECOND = DIMENSIONLESS / SECOND
_TERMS = 10  # Taylor terms of e^r for |r| <= 2^-6: the tail is below 2 (2^-6)^10 / 10!
_TERMS_FACTORIAL = 3628800  # 10! = 1 2 3 4 5 6 7 8 9 10, an integer below 2^53, exact in binary64


def exp(quantity):
    """e^u for a dimensionless u, as a range holding the exact value for every u in its range.

        e^u = (sum_{k<10} r^k / k! + tail)^(2^s),  r = u / 2^s,  |r| <= 2^-6,
        |tail| <= 2 |r|^10 / 10!;  over u's radius rho, e^u moves by at most e^v (e^rho - 1)
    """
    require(quantity, DIMENSIONLESS, "an exponent")
    if abs(quantity.value) + quantity.radius > 700.0:
        raise OverflowError(f"e^{quantity!r} lies beyond binary64's range")
    centre = _exp_point(quantity.value)
    rho = quantity.radius
    if rho == 0.0:
        return centre
    if rho >= 0.5:
        raise ValueError(f"an exponent's radius {rho!r} is too wide for the bound e^rho - 1")
    spread = rho / (1.0 - rho) * (1.0 + 2.0**-50)  # e^rho - 1 <= rho / (1 - rho), rounded up
    return centre.widened_by(Quantity(centre.upper * spread * (1.0 + 2.0**-50)))


def _exp_point(u):
    """e^u for one binary64 number u, as a range (proof: tier0.md, "Methods and proofs", exp)."""
    # frexp splits |u| = m 2^e with 1/2 <= m < 1 exactly (no rounding), so |u| < 2^e and e + 6 halvings give |r| < 2^-6.
    halvings = max(0, math.frexp(abs(u))[1] + 6) if u != 0.0 else 0
    r = Quantity(u / 2.0**halvings)  # exact: a power of two
    term, total = Quantity(1.0), Quantity(1.0)
    for k in range(1, _TERMS):
        term = term * r / k
        total = total + term
    tail = Quantity(2.0) * abs(r) ** _TERMS / Quantity(float(_TERMS_FACTORIAL))  # ranges, so rounded outward
    total = total.widened_by(Quantity(tail.upper))
    for _ in range(halvings):
        total = total * total
    return total


def position_at(x0, rate, t):
    """x(t) = x0 e^(k t): the exact place at time t of a body whose velocity is k x."""
    require(x0, METRE, "a starting position")
    require(rate, PER_SECOND, "a rate k")
    require(t, SECOND, "a time t")
    return x0 * exp(rate * t)


class RateParticle1D:
    """A point on a line whose velocity is given by its place, v = k x (A0.45).

    x: position, in m; rate: k, in 1/s. The velocity and acceleration are read from
    them, v = k x and a = k^2 x, and are never set. The particle holds nothing else.
    """

    __slots__ = ("_x", "_rate")

    def __init__(self, x, rate):
        self._rate = require(rate, PER_SECOND, "a rate k")
        self.x = x

    @property
    def x(self):
        return self._x

    @x.setter
    def x(self, value):
        self._x = require(value, METRE, "a position x")

    @property
    def rate(self):
        return self._rate

    @property
    def v(self):
        return self._rate * self._x

    @property
    def a(self):
        return self._rate * self._rate * self._x

    def step(self, dt):
        """Advance by dt with forward Euler, declaring the error it leaves out (A0.45):

            x += k x dt, its range widened by |x| u^2 / (2 (1 - u)), u = |k dt| < 1

        The exact step multiplies x by e^(k dt); e^w - 1 - w is at most w^2 / (2 (1 - |w|)) for
        every real w with |w| < 1, so u is |w| = |k| |dt|, whichever the sign of dt (A0.17).
        """
        require(dt, SECOND, "a time step dt")  # A0.2: the step is the one discreteness; its error is declared
        enforce("A0.17", decide(dt, ">", Quantity(0.0, SECOND)),  # A0.17: dt surely positive
                f"time only steps forward: dt must be surely positive, not {dt!r}", ValueError, lift=INPUT)  # fmt: skip
        u = abs(self._rate) * abs(dt)  # A0.45 with A0.17's proof: |w| = |k dt|, either sign of dt
        if u.upper >= 0.5:  # A0.45: the bound holds for |k dt| < 1; a half keeps it tight
            raise ValueError(f"|k| dt = {u!r} is not below 1/2: the step's bound fails (A0.45)")
        reach = abs(self._x) * u * u / (2.0 * (1.0 - u))  # A0.45: Euler's error this step
        self._x = (self._x + self._rate * self._x * dt).widened_by(Quantity(reach.upper, METRE))
