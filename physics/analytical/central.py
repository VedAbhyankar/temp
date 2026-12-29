"""A body about a fixed centre that pulls as r^-n, and the vector the inverse square keeps.

The pull is F(r) = F0 (a / r)^n: F0 at the scale radius a. Its potential is
    U(r) = -F0 a (a / r)^(n - 1) / (n - 1),  n other than 1,
whose slope dU/dr is F; at n = 2 it is -k / r with k = F0 a^2, Newton's form. Written in
the ratio r / a the power is of a pure number, so the proven arithmetic takes any n.

A nearly circular orbit of radius r0 swings in r at omega_r and turns at omega_phi, and
the curvature of U + l^2 / (2 m r^2) at r0 gives omega_r / omega_phi = sqrt(3 - n). The
angle from one perihelion to the next is 2 pi / sqrt(3 - n): 360 degrees at n = 2, the
orbit closed; 379.473 at n = 2.1, the long axis turning 19.473 degrees an orbit.

At n = 2 the vector A = P x L - m k r_hat is kept besides H and L (Laplace, Hamilton,
Runge; D10.17). Divided by m k it is the eccentricity vector e: it points at the
perihelion and its size is the orbit's eccentricity. In the polar coordinates (r, phi),
with p_r = m r_dot and l = p_phi,
    e = ((l^2 / r - m k) r_hat - l p_r phi_hat) / (m k).
Its Poisson bracket with H is zero at n = 2 and nonzero at any other n: there it turns
with the apse (A10.16): {e, H} is a multiple of F(r) - k / r^2, the gap between the pull
and the inverse square's, zero at r = a alone. For n other than 2, k is F0 a^2, the inverse square's strength
of equal pull at a, so e is the vector the inverse square would keep.

In a universe whose metric is bent (A1.3), the pull's distance is measured by that metric:
r |cos phi| + r |sin phi| (Manhattan's) or r max(|cos phi|, |sin phi|) (Chebyshev's). U then
depends on phi, the shift of phi is no symmetry of L, and Noether promises no angular
momentum: the momentum p_phi changes as the body moves, while the shift in time still
promises the energy.

Derivation: docs/notes/tier_notes/tier10.md, "Orbits that close".
"""

TIER = (10, "")  # the tier that introduced this module

import math

from mathematics.core.quantity import DIMENSIONLESS, METRE
from physics.analytical.coordinates import Coordinates
from physics.analytical.lagrangian import LagrangianSystem
from mathematics.core.numbers import absolute, cos, is_proven, larger, power, sin, vector

METRICS = ("euclidean", "manhattan", "chebyshev")  # A1.3: the metrics a universe may bend to


class CentralPower:
    """A pull F0 (a / r)^n toward a fixed centre: `pull` F0 in newtons at `scale` a in
    metres, `exponent` n a plain number. n other than 2 is a "what if" (A10.16)."""

    __slots__ = ("pull", "scale", "exponent")

    def __init__(self, pull, scale, exponent=2.0):
        exponent = float(exponent)
        if exponent == 1.0:  # A10.16: U is a logarithm at n = 1, outside this family
            raise ValueError("an exponent of 1 makes U a logarithm, outside this family (A10.16)")
        self.pull, self.scale, self.exponent = pull, scale, exponent

    @property
    def what_if(self):
        """Whether n is other than 2: a law of another universe, flagged (A10.16)."""
        return self.exponent != 2.0  # A10.16: the eccentricity vector is promised at n = 2 alone

    def potential(self, r, pull, scale):
        """U(r) = -F0 a (a / r)^(n - 1) / (n - 1), in either arithmetic."""
        n = self.exponent
        if n == 2.0:
            return -(pull * scale * scale) / r
        return -(pull * scale) * power(r / scale, 1.0 - n) / (n - 1.0)

    def apse_turn(self):
        """2 pi / sqrt(3 - n) - 2 pi: how far a nearly circular orbit's long axis turns each
        orbit, in radians (a float), for n below 3."""
        if self.exponent >= 3.0:
            raise ValueError("at n of 3 or more no circular orbit is stable: Cotes's spirals")
        return 2.0 * math.pi * (1.0 / math.sqrt(3.0 - self.exponent) - 1.0)

    def __repr__(self):
        return f"CentralPower(F0 = {self.pull} at a = {self.scale}, n = {self.exponent})"


def orbit(force, mass, name="a body about a centre", metric="euclidean"):
    """A body of `mass` about the fixed centre of `force`, in the coordinates (r, phi); the
    pull's distance by `metric`, Euclidean in our universe (A1.3)."""
    if metric not in METRICS:  # A1.3: the metrics a scene may bend to
        raise ValueError(f"a metric is one of {METRICS}, not {metric!r} (A1.3)")

    def places(q, t, p):
        return [q[0] * vector(cos(q[1]), sin(q[1]))]

    def potential(q, t, p):
        return force.potential(distance(q), p.pull, p.scale)

    def distance(q):
        """The centre's distance by the universe's metric (A1.3)."""
        if metric == "euclidean":
            return q[0]
        c, s = absolute(cos(q[1])), absolute(sin(q[1]))
        return q[0] * (c + s if metric == "manhattan" else larger(c, s))  # A1.3 bent

    system = LagrangianSystem(
        Coordinates(("r", METRE), ("phi", DIMENSIONLESS)),
        {"mass": mass, "pull": force.pull, "scale": force.scale},
        potential,
        places=places,
        masses=("mass",),
        name=name,
    )
    system.force, system.metric = force, metric
    return system


def eccentricity_vector(system, q, p):
    """e = ((l^2 / r - m k) r_hat - l p_r phi_hat) / (m k), k = F0 a^2, in either
    arithmetic: kept at n = 2, turning with the apse elsewhere (A10.16)."""
    params = system.p(is_proven(q))
    r, phi = q
    p_r, l = p
    mk = params.mass * params.pull * params.scale * params.scale
    radial = (l * l / r - mk) / mk
    across = -(l * p_r) / mk
    c, s = cos(phi), sin(phi)
    return vector(radial * c - across * s, radial * s + across * c)
