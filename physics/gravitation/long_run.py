"""A long run: bodies pulling one another for decades and centuries, in binary64 floats (A5.29).

A World carries every range through every step (A5.23 to A5.25), and pays for it: four bodies
in three axes take 3.5 ms a step with quantities alone, before the sensitivity's columns. Halley's
comet from 1682 to 1759 at a quarter of a day is 112 000 steps, an hour and more, against the
two minutes a preset may take (docs/project/plans/decisions.md, decision 6); Le Verrier's inverse
problem asks for hundreds of such runs. That is this module's triggering failure.

A LongRun steps the same law by the same integrator, velocity Verlet (A5.5), with the
nominal values alone, as binary64 floats: about 18 microseconds a step for four bodies, two
hundred times faster. What it gives up, and what stands in for it:

- the step's truncation: estimated by the same run at half the step (A5.6's half-step
  comparison, done on the whole run). A result r of a method of order p = 2 is
  r_h = r + C h^p + ..., so r_h - r_(h/2) = C h^p (1 - 2^-p), and

      error(r_(h/2)) ~ |r_h - r_(h/2)| / (2^p - 1) = |r_h - r_(h/2)| / 3,

  labelled an estimate (decision 8);
- the inputs' ranges: carried by runs from other inputs, made by whoever asks;
- the rounding: each operation rounds by at most u = 2^-53 of its result; it is far below
  the truncation and is not counted separately (an estimate, A5.29).

Each body is given by its mass parameter G M, the product as measured: G is known to 22 parts
per million, the Sun's G M to one part in 10^10 (Park et al. 2021, Table 2). A body of G M
zero is pulled and pulls nothing: a comet.

The law is gravity.acceleration's, a = -G M d / |d|^3, d the place minus the source's
(A5.1, A5.3); here its components are written out, one line per axis, because a Vector of
quantities costs the two hundred times above. The vector law stays in gravity.py; this is its
float twin, checked against it in tests/test_tier5_long_run.py.

Derivation: docs/notes/tier_notes/tier5.md, "A long run, in floats".
"""

TIER = (5, "")  # the tier that introduced this module

import math

from mathematics.core.quantity import METRE, METRE_PER_SECOND, Dimension, require
from physics.dynamics.closed_form import checked_vector

GM = Dimension(length=3, time=-2)
ORDER = 2  # velocity Verlet's order (A5.5)


class LongRun:
    """Bodies under one another's pull, stepped by velocity Verlet in floats (A5.29).

    names: one per body; gms: their G M, quantities in m^3/s^2; places, velocities: Vectors
    of three axes, in m and m/s, in one inertial frame. Only the middles of the ranges are
    used: a LongRun is one nominal run (A5.29).
    """

    def __init__(self, names, gms, places, velocities, time=0.0):
        if not len(names) == len(gms) == len(places) == len(velocities):
            raise ValueError("a long run needs a G M, a place and a velocity for every body")
        for gm, x, v in zip(gms, places, velocities):
            require(gm, GM, "a body's G M")
            if gm.value < 0.0:  # A5.29: a mass parameter is zero (a comet) or above
                raise ValueError(f"a body's G M is zero or above, not {gm}")
            if x.axes != 3 or v.axes != 3:  # A5.29: the sky has three axes
                raise ValueError("a long run is worked in three axes")
            checked_vector(x, METRE, "a place")
            checked_vector(v, METRE_PER_SECOND, "a velocity")
        self.names = list(names)
        self.gms = [gm.value for gm in gms]
        self.x = [[c.value for c in p] for p in places]
        self.v = [[c.value for c in w] for w in velocities]
        self.time = float(time)
        self._a = None

    def copy(self):
        """A twin with the same state, stepped on its own from here."""
        twin = object.__new__(LongRun)
        twin.names, twin.gms, twin.time = self.names, self.gms, self.time
        twin.x = [list(p) for p in self.x]
        twin.v = [list(w) for w in self.v]
        twin._a = None if self._a is None else [list(c) for c in self._a]
        return twin

    def index(self, name):
        return self.names.index(name)

    def accelerations(self, x=None):
        """a_i = sum over j of G M_j (x_j - x_i) / |x_j - x_i|^3, each pair once (A5.1, A5.3)."""
        x = self.x if x is None else x
        n = len(x)
        a = [[0.0, 0.0, 0.0] for _ in range(n)]
        gms = self.gms
        for i in range(n):
            xi, ai = x[i], a[i]
            for j in range(i + 1, n):
                xj, aj = x[j], a[j]
                dx, dy, dz = xj[0] - xi[0], xj[1] - xi[1], xj[2] - xi[2]
                r2 = dx * dx + dy * dy + dz * dz
                if not r2 > 0.0:  # A5.29: two bodies at one place have no pull defined
                    raise ValueError(f"{self.names[i]} and {self.names[j]} met: no pull defined")
                s = 1.0 / (r2 * math.sqrt(r2))
                pi, pj = gms[j] * s, gms[i] * s
                ai[0] += pi * dx
                ai[1] += pi * dy
                ai[2] += pi * dz
                aj[0] -= pj * dx
                aj[1] -= pj * dy
                aj[2] -= pj * dz
        return a

    def step(self, h):
        """One step of velocity Verlet (A5.5): x' = x + h v + h^2/2 a, v' = v + h/2 (a + a')."""
        if not h > 0.0:  # A5.29: time only steps forward
            raise ValueError(f"a long run steps forward: h = {h} s is refused")
        a = self._a if self._a is not None else self.accelerations()
        half = 0.5 * h * h
        x1 = [
            [p[k] + h * w[k] + half * c[k] for k in range(3)] for p, w, c in zip(self.x, self.v, a)
        ]
        a1 = self.accelerations(x1)
        self.v = [
            [w[k] + 0.5 * h * (c[k] + c1[k]) for k in range(3)] for w, c, c1 in zip(self.v, a, a1)
        ]
        self.x, self._a = x1, a1
        self.time += h

    def run(self, h, duration, watch=None):
        """Step by h for `duration` seconds, a whole number of steps (A5.29); after each step
        call watch(self, before), `before` the run as it was at the step's start."""
        for _ in range(whole_steps(h, duration)):
            before = self.copy() if watch is not None else None
            self.step(h)
            if watch is not None:
                watch(self, before)

    def relative(self, body, centre):
        """(place, velocity) of `body` relative to `centre`, as float triples (m, m/s)."""
        i, j = self.index(body), self.index(centre)
        return (
            [self.x[i][k] - self.x[j][k] for k in range(3)],
            [self.v[i][k] - self.v[j][k] for k in range(3)],
        )

    def energy_per_unit_g(self):
        """E / G = sum m_i v_i^2 / 2 - sum G m_i m_j / r_ij, in G M units (m^5/s^4), read
        after the steps and used by nothing (A3.5): kept by the law, drifting with the step."""
        kinetic = sum(
            gm * (w[0] ** 2 + w[1] ** 2 + w[2] ** 2) / 2 for gm, w in zip(self.gms, self.v)
        )
        potential = 0.0
        for i in range(len(self.x)):
            for j in range(i + 1, len(self.x)):
                d = [self.x[i][k] - self.x[j][k] for k in range(3)]
                potential -= self.gms[i] * self.gms[j] / math.sqrt(sum(c * c for c in d))
        return kinetic + potential


def closest_approaches(run, body, centre, h, duration):
    """The times at which `body` passes closest to `centre` (a perihelion), over `duration`.

    The radial rate s = d . u (d, u the place and velocity relative to the centre) crosses
    from below zero to above at each closest approach. Inside the step that crosses it, the
    moment is found by bisection on the length of one Verlet step from the step's start: the
    same integrator, to within its own error (A5.29).
    """
    found = []

    def rate(state):
        d, u = state.relative(body, centre)
        return d[0] * u[0] + d[1] * u[1] + d[2] * u[2]

    def watch(now, before):
        if rate(before) < 0.0 <= rate(now):
            low, high = 0.0, h
            for _ in range(48):
                mid = 0.5 * (low + high)
                trial = before.copy()
                trial.step(mid)
                if rate(trial) < 0.0:
                    low = mid
                else:
                    high = mid
            found.append(before.time + 0.5 * (low + high))

    run.run(h, duration, watch)
    return found


def _units(x):
    """A float in units of 2^-1074, the least subnormal: an exact integer, every binary64 float
    being a whole multiple of it (IEEE 754-2019, section 3.4)."""
    numerator, denominator = x.as_integer_ratio()  # denominator a power of two, at most 2^1074
    return numerator * (2**1074 // denominator)


def whole_steps(h, duration):
    """The number n of steps of h in `duration`, refused unless the floats can be n whole steps
    (A5.29).

    h and duration are binary64 floats, each the float nearest an exact value h*, D* (a decimal
    typed, or a quotient such as a period over a number of steps) with D* = n h*. Rounding to
    nearest moves a value by at most half an ulp of the float it gives, so |h - h*| ≤ ulp(h)/2
    and |duration - D*| ≤ ulp(duration)/2, and

        |duration - n h| ≤ |duration - D*| + n |h* - h| ≤ (ulp(duration) + n ulp(h)) / 2.

    Both sides are compared as exact integers in units of 2^-1074 (`_units`), with no rounding:
    no whole-steps pair is refused. Conversely, a pair within the bound is met by some h*, D*
    within half an ulp of h and duration with D* = n h*, so the check accepts no pair the floats
    rule out, save where h or duration is a power of two, whose rounding reaches only ulp/4
    below it: there the bound is wider than the floats allow by at most (n ulp(h) + ulp(duration))
    / 4. n is round(duration / h): the quotient lies within 2^-51 n of n, so it rounds to n
    while n < 2^50. Past that a whole-steps pair may be refused; a wrong one is not accepted.
    """
    if not h > 0.0 or not duration >= 0.0:  # A5.29: time only steps forward
        raise ValueError(f"a long run steps forward: h = {h} s, {duration} s is refused")
    count = round(duration / h)
    gap = 2 * abs(_units(duration) - count * _units(h))
    if gap > _units(math.ulp(duration)) + count * _units(math.ulp(h)):  # A5.29: derived above
        raise ValueError(f"{duration} s is not a whole number of steps of {h} s (A5.29)")
    return count


def richardson(coarse, fine, order=ORDER):
    """The estimated error of the finer result: |coarse - fine| / (2^p - 1) (A5.6, A5.29).

    coarse at step h, fine at h/2; the error of the coarse one is 2^p times this."""
    return abs(coarse - fine) / (2**order - 1)
