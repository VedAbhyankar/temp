"""Coulomb's law of friction: a static and a kinetic coefficient, and whether a point slides.

At rest, the friction at a point is whatever keeps the surfaces from sliding, up to
mu_s N; sliding, it is mu_k N against the sliding. In a flat scene the forces the law
allows fill a wedge of half-angle atan mu_s about the normal, two clamps on one number.
Derivation: docs/notes/tier_notes/tier8.md, "Friction, an empirical law".
"""

TIER = (8, "")  # the tier that introduced this module

import math

from mathematics.core.quantity import DIMENSIONLESS, Quantity, between, require

STICKS, SLIDES = "sticks", "slides"
OURS = "coulomb"  # A8.3, ours: both at least zero, kinetic at most static
PUSHING = "friction that pushes"  # A8.3 bent: a kinetic coefficient below zero
INVERTED = "static below kinetic"  # A8.3 bent: kinetic above static
RULES = (OURS, PUSHING, INVERTED)


def _is_number(value):
    return isinstance(value, (int, float)) and not isinstance(value, bool) and math.isfinite(value)


class ReposeLaw:
    """Dieterich's law of static friction with the time at rest, mu_s(t) = mu0 + b ln(1 + t / c).

    mu0: the coefficient at zero rest, b: the rise per unit of ln(1 + t / c), c: the time scale
    in seconds, all plain numbers (A8.24). The logarithm rises by b ln 10 each decade of time
    well past c, and has no ceiling; Coulomb's data levelled off within minutes.
    """

    __slots__ = ("mu0", "b", "c")

    def __init__(self, mu0, b, c):
        for name, value in (("mu0", mu0), ("b", b), ("c", c)):
            if not _is_number(value):
                raise ValueError(
                    f"the repose law's {name} is a plain number, not {value!r} (A8.24)"
                )
        if mu0 < 0.0 or b < 0.0 or c <= 0.0:  # A8.24: a coefficient at least zero, rising, a scale
            raise ValueError(
                f"the repose law needs mu0 >= 0, b >= 0 and c > 0, not {mu0!r}, {b!r}, {c!r} "
                "(A8.24)"
            )
        self.mu0, self.b, self.c = float(mu0), float(b), float(c)

    def static_at(self, rest):
        """The static coefficient after `rest` seconds at rest, a range (A8.24).

        The law rises with the time, so each end of the range is the law at the rest time,
        moved outward by two units in the last place, more than the logarithm's rounding.
        """
        if not _is_number(rest):
            raise ValueError(f"a rest time is a number of seconds, not {rest!r} (A8.24)")
        if rest < 0.0:
            raise ValueError(f"a rest time is at least zero, not {rest!r} s (A8.24)")
        value = self.mu0 + self.b * math.log1p(rest / self.c)  # A8.24: mu0 + b ln(1 + t / c)
        low, high = value, value
        for _ in range(2):
            low, high = math.nextafter(low, -math.inf), math.nextafter(high, math.inf)
        return between(Quantity(low, DIMENSIONLESS), Quantity(high, DIMENSIONLESS))

    def __repr__(self):
        return f"ReposeLaw(mu0={self.mu0}, b={self.b}, c={self.c})"


class SaturatingRepose:
    """The single-timescale saturating law of static friction at rest (A8.24):
    mu_s(t) = mu_inf - (mu_inf - mu0) exp(-t / tau).

    mu0: the coefficient at zero rest, mu_inf: the level it approaches, tau: the time scale in
    seconds. Fitted to Coulomb's oak on oak (1785): the fit is rejected there beyond 5 sigma, since
    the rise over the first seconds and the slow creep after two need two time scales (A8.24).
    """

    __slots__ = ("mu0", "mu_inf", "tau")

    def __init__(self, mu0, mu_inf, tau):
        for name, value in (("mu0", mu0), ("mu_inf", mu_inf), ("tau", tau)):
            if not _is_number(value):
                raise ValueError(
                    f"the saturating law's {name} is a plain number, not {value!r} (A8.24)"
                )
        if mu0 < 0.0 or mu_inf < mu0 or tau <= 0.0:  # A8.24: rising from at least zero, a scale
            raise ValueError(
                f"the saturating law needs 0 <= mu0 <= mu_inf and tau > 0, not {mu0!r}, "
                f"{mu_inf!r}, {tau!r} (A8.24)"
            )
        self.mu0, self.mu_inf, self.tau = float(mu0), float(mu_inf), float(tau)

    def static_at(self, rest):
        """The static coefficient after `rest` seconds at rest, a range (A8.24): the law rises
        with the time, so each end is the law at the rest time, moved outward by two units in the
        last place."""
        if not _is_number(rest):
            raise ValueError(f"a rest time is a number of seconds, not {rest!r} (A8.24)")
        if rest < 0.0:
            raise ValueError(f"a rest time is at least zero, not {rest!r} s (A8.24)")
        value = self.mu_inf - (self.mu_inf - self.mu0) * math.exp(-rest / self.tau)  # A8.24
        low, high = value, value
        for _ in range(2):
            low, high = math.nextafter(low, -math.inf), math.nextafter(high, math.inf)
        return between(Quantity(low, DIMENSIONLESS), Quantity(high, DIMENSIONLESS))

    def __repr__(self):
        return f"SaturatingRepose(mu0={self.mu0}, mu_inf={self.mu_inf}, tau={self.tau})"


class Friction:
    """A pair of surfaces' coefficients: static, at rest, and kinetic, sliding (A8.1, A8.3).

    repose: a ReposeLaw or a SaturatingRepose for the static coefficient, or None for a
    constant one (A8.24).
    """

    __slots__ = ("static", "kinetic", "rule", "repose")

    def __init__(self, static, kinetic, rule=OURS, repose=None):
        self.static, self.kinetic = checked_friction(static, kinetic, rule)
        self.rule = rule
        # A8.3, A8.24: refused only where kinetic friction is certainly above the law's start; a
        # start equal to mu_k lies within the rounding of both ranges
        if repose is not None and rule == OURS and kinetic.lower > repose.static_at(0.0).upper:
            raise ValueError(
                f"the repose law starts at mu0 = {repose.mu0}, below kinetic friction {kinetic!r}: "
                "static friction at rest is at least kinetic friction (A8.3, A8.24)"
            )
        self.repose = repose

    def coefficient(self, state, rest=0.0):
        """The coefficient that clamps a point in this state: mu_s sticking, mu_k sliding (A8.2).

        A sticking point with a repose law has mu_s(rest) at its rest time (A8.24); without one,
        mu_s whatever its rest time (A8.24: a constant coefficient is the default).
        """
        if state == STICKS:
            if self.repose is not None:
                return self.repose.static_at(rest)  # A8.24: the static coefficient at rest
            return self.static
        return self.kinetic

    def __repr__(self):
        return f"Friction(static={self.static}, kinetic={self.kinetic})"


def checked_friction(static, kinetic, rule=OURS):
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
