"""A helix: a body turning about the z axis at radius R while it climbs at c, in closed form.

In vector notation with unit vectors x̂, ŷ, ẑ and ê(θ) = cos θ x̂ + sin θ ŷ:

    r(t) = R ê(θ) + c t ẑ
    v(t) = R ω ê(θ + π/2) + c ẑ
    a(t) = −R ω² ê(θ)
    j(t) = −R ω³ ê(θ + π/2)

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

# Unit vectors: x̂, ŷ, ẑ (dimensionless)
X = Vector3(Quantity(1.0), Quantity(0.0), Quantity(0.0))
Y = Vector3(Quantity(0.0), Quantity(1.0), Quantity(0.0))
Z = Vector3(Quantity(0.0), Quantity(0.0), Quantity(1.0))


def _radial_unit(theta):
    """The radial unit vector at angle θ: ê(θ) = cos θ x̂ + sin θ ŷ."""
    return cos(theta) * X + sin(theta) * Y


def _transverse_unit(theta):
    """The transverse unit vector at angle θ: ê(θ + π/2) = −sin θ x̂ + cos θ ŷ."""
    return -sin(theta) * X + cos(theta) * Y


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
        return radius * _radial_unit(theta) + (climb * t) * Z

    def v(t):
        theta = angle(t)
        return (radius * rate) * _transverse_unit(theta) + climb * Z

    def a(t):
        theta = angle(t)
        return -(radius * rate * rate) * _radial_unit(theta)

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
    w = rate
    v = (radius * w) * _transverse_unit(theta) + climb * Z
    a = -(radius * w * w) * _radial_unit(theta)
    j = -(radius * w * w * w) * _transverse_unit(theta)
    return v, a, j
