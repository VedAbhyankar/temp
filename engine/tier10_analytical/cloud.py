"""A cloud of states in phase space, and the area its boundary holds: Liouville's theorem.

Hamilton's flow has no sources: its velocity X = (dH/dp, -dH/dq) has divergence
d2H/dq dp - d2H/dp dq = 0, so a region of phase space keeps its 2n-volume as it moves
(Liouville). More holds: the flow is symplectic, and for any closed loop of states,

    I = sum_i (loop integral of p_i dq_i),

the sum of the loop's oriented areas projected on each plane (q_i, p_i), is kept (Poincare's
integral invariant). With one degree of freedom, I is the area the loop encloses. A step
keeps I exactly when its Jacobian is symplectic (A10.7), whatever the step's error in the
places: a linear step maps a polygon to a polygon, and multiplies the area by det Phi,
1 for Stormer-Verlet, 1 + (omega h)^2 for forward Euler on an oscillator.

The cloud is its boundary, a loop of states, each stepped as its own system. Its I is the
trapezoid sum around the loop, exact for the polygon through the points. The curve between
them is not stepped; the polygon's error is estimated by Richardson's rule from the loop of
every other point, whose error is four times as large for a smooth loop: (I_N - I_N/2) / 3.
A loop stretched into a filament outruns its points, and the estimate grows to say so
(A10.19).

Derivation: docs/tier_notes/tier10.md, "Phase space, and Liouville's theorem".
"""

import math

from engine.tier0_kinematics_scalar.portable import compensated_sum
from engine.tier10_analytical.coordinates import PhaseState


class PhaseCloud:
    """A loop of phase states about a centre: its points, stepped together (A10.19)."""

    def __init__(self, points):
        if len(points) < 8 or len(points) % 2:  # A10.19: Richardson needs every other point
            raise ValueError(
                f"a cloud's loop needs an even number of points, at least 8, not {len(points)}"
                " (A10.19)"
            )
        self.points = list(points)

    @classmethod
    def disc(cls, centre, spread_q, spread_p, count, coordinate=0):
        """An ellipse of `count` states about `centre` in the plane (q_i, p_i), i the
        coordinate; its half-axes spread_q and spread_p. Its area is pi spread_q spread_p."""
        points = []
        for k in range(count):
            angle = 2.0 * math.pi * k / count
            q, p = list(centre.q), list(centre.p)
            q[coordinate] += spread_q * math.cos(angle)
            p[coordinate] += spread_p * math.sin(angle)
            points.append(PhaseState(q, p, centre.t))
        return cls(points)

    @property
    def t(self):
        return self.points[0].t

    def stepped(self, step):
        """The cloud one step on: each point by `step`, a map of phase states."""
        return PhaseCloud([step(point) for point in self.points])

    def invariant(self, every=1):
        """I = sum_i loop integral p_i dq_i on the polygon of every `every`-th point."""
        loop = self.points[::every]
        n = len(loop[0].q)
        total = 0.0
        for k, a in enumerate(loop):
            b = loop[(k + 1) % len(loop)]
            for i in range(n):
                total += 0.5 * (a.p[i] + b.p[i]) * (b.q[i] - a.q[i])
        return -total  # counterclockwise in (q, p) is positive

    def area(self):
        """(I, its estimate): the polygon's I, and Richardson's (I_N - I_N/2) / 3 (A10.19)."""
        whole, half = self.invariant(), self.invariant(2)
        return whole, abs(whole - half) / 3.0

    def spread(self):
        """The largest distance in phase space between two neighbours on the loop, each
        component in its SI unit: how far the loop has outrun its points."""
        worst = 0.0
        for k, a in enumerate(self.points):
            b = self.points[(k + 1) % len(self.points)]
            gap = math.sqrt(compensated_sum((x - y) ** 2 for x, y in zip(a.flat(), b.flat())))
            worst = max(worst, gap)
        return worst
