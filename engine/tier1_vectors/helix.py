"""A helix: a body turning about the z axis at radius R while it climbs at c, in closed form.

    r(t) = (R cos ωt, R sin ωt, c t)
    v(t) = (-R ω sin ωt, R ω cos ωt, c)
    a(t) = (-R ω² cos ωt, -R ω² sin ωt, 0)
    j(t) = ( R ω³ sin ωt, -R ω³ cos ωt, 0)

Its triad (v, a, j) has the triple product v · (a × j) = c R² ω⁵, the same at every moment:
the sign of c ω, positive for a helix that turns counterclockwise seen from +z while it
climbs (a right-handed screw), negative for its mirror image. With c = 0 the helix is a
circle in the plane z = 0, a wheel whose axle lies along z. Every value carries its proven
range (A1.20), the sines and cosines of A1.8.

Derivation: docs/tier_notes/tier1.md, "Handedness" (re-opening 12).
"""

from engine.tier0_kinematics_scalar.quantity import (
    METRE,
    METRE_PER_SECOND,
    SECOND,
    Quantity,
    require,
)
from engine.tier1_vectors.angles import cos, reduced, sin
from engine.tier1_vectors.curvilinear import PER_SECOND, Path
from engine.tier1_vectors.vector import Vector3


def helix(radius, rate, climb):
    """The helix as an engine Path (A1.20): radius R, rate of turning ω in rad/s, climb c in m/s.

    A body on it is prescribed its path, and the path's closed form gives its place, velocity
    and acceleration; its jerk is helix_triad's.
    """
    require(radius, METRE, "a radius")
    require(rate, PER_SECOND, "a rate of turning")
    require(climb, METRE_PER_SECOND, "a climb speed")

    def angle(t):
        return reduced(rate * t)

    def r(t):
        theta = angle(t)
        return Vector3(radius * cos(theta), radius * sin(theta), climb * t)

    def v(t):
        theta = angle(t)
        return Vector3(-(radius * rate) * sin(theta), (radius * rate) * cos(theta), climb)

    def a(t):
        theta = angle(t)
        level = Quantity(0.0, (radius * rate * rate).dimension)
        return Vector3(-(radius * rate * rate) * cos(theta), -(radius * rate * rate) * sin(theta),
                       level)  # fmt: skip

    def bound(order, t0, t1):
        # |r'''| = R |ω|³ and |r''''| = R |ω|⁴ at every moment: the bounds hold everywhere.
        size = abs(rate)
        power = size * size * size if order == 3 else size * size * size * size
        return abs(radius) * power

    parts = {"radius": radius, "rate": rate, "climb": climb}
    return Path("helix", parts, r, v, a, bound)


def helix_triad(radius, rate, climb, t):
    """The velocity, acceleration and jerk (v, a, j) of the helix at moment t, the triad whose
    triple product is c R² ω⁵ (A1.20). Each is a vector of its dimension in three axes.
    """
    require(t, SECOND, "a time t")
    theta = reduced(rate * t)
    c, s = cos(theta), sin(theta)
    w = rate
    v = Vector3(-(radius * w) * s, (radius * w) * c, climb)
    a = Vector3(-(radius * w * w) * c, -(radius * w * w) * s,
                Quantity(0.0, (radius * w * w).dimension))  # fmt: skip
    j = Vector3((radius * w * w * w) * s, -(radius * w * w * w) * c,
                Quantity(0.0, (radius * w * w * w).dimension))  # fmt: skip
    return v, a, j
