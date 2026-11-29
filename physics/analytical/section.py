"""Poincare's sections: where a run crosses a surface of its state space, and in which window.

A section is the surface q_i = c, crossed in one sense (upward: q_dot_i > 0). Between two
states of a run, h apart, that lie on either side of it, the crossing is found on the step's
interpolant. The interpolant of order five, of Hermite's form, matches q, q_dot and q_ddot at
both ends,

    q(s) = q0 H0 + h v0 H1 + h^2 a0 H2 + h^2 a1 H3 + h v1 H4 + q1 H5,   s = (t - t0) / h,
    H0 = 1 - 10 s^3 + 15 s^4 - 6 s^5      H5 = 10 s^3 - 15 s^4 + 6 s^5
    H1 = s - 6 s^3 + 8 s^4 - 3 s^5        H4 = -4 s^3 + 7 s^4 - 3 s^5
    H2 = (s^2 - 3 s^3 + 3 s^4 - s^5) / 2  H3 = (s^3 - 2 s^4 + s^5) / 2,

each H_k one at its own end condition and zero at the other five (checked in the notes). Its
error is of order h^6; the cubic of Hermite's form, matching q and q_dot alone, errs by order
h^4. The crossing time is the quintic's root, and its window is the distance to the cubic's
root: an estimate of the cubic's error, which bounds the quintic's by the factor h^2 the
orders differ by, labelled an estimate (A10.14). The state at the crossing is the quintic for
q and its derivative for q_dot.

Derivation: docs/notes/tier_notes/tier10.md, "Poincare's sections".
"""

TIER = (10, "")  # the tier that introduced this module

from physics.analytical.coordinates import State

BISECTIONS = 60  # halvings of the step's [0, 1]: below a unit roundoff of s


class Crossing:
    """A crossing of a section: its time, the state there (floats) and the time window
    within which it lies by the estimate (A10.14)."""

    __slots__ = ("t", "q", "q_dot", "p", "window")

    def __init__(self, t, q, q_dot, p, window):
        self.t, self.q, self.q_dot, self.p, self.window = t, q, q_dot, p, window

    def __repr__(self):
        return f"Crossing(t = {self.t:.9g} s +- {self.window:.2g} s, q = {self.q})"


class PoincareSection:
    """The surface q_[coordinate] = value, crossed with q_dot of the sign `upward` asks. An
    angle that winds is cut at every value + k `period` (2 pi for an angle): the section is
    then a surface of the angle on its circle."""

    def __init__(self, coordinate, value=0.0, upward=True, period=None):
        self.coordinate, self.value, self.upward = coordinate, float(value), upward
        self.period = None if period is None else float(period)

    def side(self, state, target=None):
        """q_i - c, signed so that a crossing in the asked sense goes from below zero to above."""
        gap = state.q[self.coordinate] - (self.value if target is None else target)
        return gap if self.upward else -gap

    def _target(self, before, after):
        """The copy of the surface, c + k period, the step crosses in the asked sense, or
        None: the one nearest the step's start and its two neighbours are tried."""
        if self.period is None:
            nearest, tried = self.value, (0,)
        else:
            turns = round((before.q[self.coordinate] - self.value) / self.period)
            nearest, tried = self.value + turns * self.period, (0, 1, -1)
        for k in tried:
            target = nearest + k * (self.period or 0.0)
            if self.side(before, target) < 0.0 <= self.side(after, target):
                return target
        return None

    def crossing(self, system, before, after):
        """The crossing between two states h apart (floats), or None where the run does not
        cross in the asked sense within the step (A10.14)."""
        target = self._target(before, after)
        if target is None:
            return None
        h = after.t - before.t
        a0 = system.accelerations(list(before.q), list(before.q_dot), before.t)
        a1 = system.accelerations(list(after.q), list(after.q_dot), after.t)
        i = self.coordinate
        ends = (before.q[i], before.q_dot[i], a0[i], after.q[i], after.q_dot[i], a1[i])
        fine = _root(lambda s: _quintic(ends, h, s) - target)
        coarse = _root(lambda s: _cubic(ends, h, s) - target)
        window = abs(fine - coarse) * h  # A10.14: the cubic's distance from the quintic's root
        q, q_dot = [], []
        for k in range(len(before.q)):
            each = (before.q[k], before.q_dot[k], a0[k], after.q[k], after.q_dot[k], a1[k])
            q.append(_quintic(each, h, fine))
            q_dot.append(_quintic_rate(each, h, fine))
        t = before.t + fine * h
        p = [float(x) for x in system.momenta(q, q_dot, t)]
        return Crossing(t, q, q_dot, p, window)

    def crossings(self, system, run):
        """Every crossing of a run, a list of States in time order (A10.14)."""
        found = []
        for before, after in zip(run, run[1:]):
            hit = self.crossing(system, before, after)
            if hit is not None:
                found.append(hit)
        return found


def _root(f):
    """The root of f on [0, 1], f(0) < 0 <= f(1) or the reverse, by bisection."""
    lo, hi = 0.0, 1.0
    rising = f(lo) < f(hi)
    for _ in range(BISECTIONS):
        mid = 0.5 * (lo + hi)
        if (f(mid) < 0.0) == rising:
            lo = mid
        else:
            hi = mid
    return 0.5 * (lo + hi)


def _cubic(ends, h, s):
    q0, v0, _, q1, v1, _ = ends
    s2, s3 = s * s, s * s * s
    return (
        q0 * (2 * s3 - 3 * s2 + 1)
        + h * v0 * (s3 - 2 * s2 + s)
        + q1 * (3 * s2 - 2 * s3)
        + h * v1 * (s3 - s2)
    )


def _quintic(ends, h, s):
    q0, v0, a0, q1, v1, a1 = ends
    s2, s3, s4, s5 = s**2, s**3, s**4, s**5
    return (
        q0 * (1 - 10 * s3 + 15 * s4 - 6 * s5)
        + h * v0 * (s - 6 * s3 + 8 * s4 - 3 * s5)
        + h * h * a0 * 0.5 * (s2 - 3 * s3 + 3 * s4 - s5)
        + h * h * a1 * 0.5 * (s3 - 2 * s4 + s5)
        + h * v1 * (-4 * s3 + 7 * s4 - 3 * s5)
        + q1 * (10 * s3 - 15 * s4 + 6 * s5)
    )


def _quintic_rate(ends, h, s):
    """d/dt of the quintic: its slope in s over h."""
    q0, v0, a0, q1, v1, a1 = ends
    s2, s3, s4 = s**2, s**3, s**4
    return (
        q0 * (-30 * s2 + 60 * s3 - 30 * s4) / h
        + v0 * (1 - 18 * s2 + 32 * s3 - 15 * s4)
        + h * a0 * 0.5 * (2 * s - 9 * s2 + 12 * s3 - 5 * s4)
        + h * a1 * 0.5 * (3 * s2 - 8 * s3 + 5 * s4)
        + v1 * (-12 * s2 + 28 * s3 - 15 * s4)
        + q1 * (30 * s2 - 60 * s3 + 30 * s4) / h
    )


def triangle_area(points):
    """The signed area of a triangle of three section points (q, p): half the cross product
    of two of its sides."""
    (x0, y0), (x1, y1), (x2, y2) = points
    return 0.5 * ((x1 - x0) * (y2 - y0) - (x2 - x0) * (y1 - y0))


def on_energy(system, q, given_rate, which, energy, t=0.0):
    """The start with coordinates q, every velocity given but the `which`th, whose positive
    value puts the energy function at `energy`: h is quadratic in that velocity, so three
    evaluations give its coefficients exactly and the larger root is taken (floats)."""

    def h_at(v):
        rates = list(given_rate)
        rates[which] = v
        return float(system.energy_function(list(q), rates, t))

    middle, up, down = h_at(0.0), h_at(1.0), h_at(-1.0)
    a, b, c = 0.5 * (up + down) - middle, 0.5 * (up - down), middle - energy
    disc = b * b - 4.0 * a * c
    if a <= 0.0 or disc < 0.0:
        raise ValueError("no velocity reaches that energy from these coordinates")
    rates = list(given_rate)
    rates[which] = (-b + disc**0.5) / (2.0 * a)
    return State(list(q), rates, t)
