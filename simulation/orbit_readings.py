"""Readings of a body's orbit about another: the two-body energy, the angular momentum and the
eccentricity vector, the Laplace-Runge-Lenz vector divided by G M (docs/tier_notes/tier5.md,
"Capture into orbit").

For the body's place r and velocity v relative to the primary, and mu = G (M + m):

    h = r x v                       the angular momentum per unit reduced mass
    e = (v x h) / mu - r / |r|      the eccentricity vector
    eps = v . v / 2 - mu / |r|      the energy per unit reduced mass

In the Kepler problem, the two bodies alone, h, e and eps are constant: dh/dt = v x v + r x a
= 0 since a is along r, and d(v x h)/dt = a x h = mu d(r / |r|)/dt, so e is constant (the
derivation in full is in the notes). The sign of eps decides the orbit: eps < 0 bound (an
ellipse, |e| < 1), eps >= 0 unbound (a parabola or a hyperbola, |e| >= 1); and
|e|^2 = 1 + 2 eps |h|^2 / mu^2 ties the two together.

A plane's vectors are lifted into space for the cross products (z = 0) and the eccentricity
vector is laid back in the plane; the lift and the laying back are the two changes of
representation, written once each below. Every number is a Quantity with its range, so the
verdict "bound" is proven only where the whole range of eps lies below zero (A5.45).
"""

from engine.tier0_kinematics_scalar.quantity import DIMENSIONLESS, Quantity, sqrt
from engine.tier1_vectors.vector import Vector
from engine.tier5_gravitation.units import G


def in_space(vector):
    """A vector of a plane as the same vector in space, its z component an exact zero."""
    if vector.axes == 3:
        return vector
    return Vector(*vector.components, Quantity(0.0, vector.dimension))


def in_plane(vector, axes):
    """A vector of space laid back in the plane of a scene of `axes` axes (its z dropped:
    the vectors read here lie in the plane, z exactly zero)."""
    if axes == 3:
        return vector
    return Vector(*vector.components[:2])


def _gm(reading):
    return reading.gm if reading.gm is not None else G * reading.mass


def kepler_state(scene, primary_id, body_id):
    """The two-body readings of `body_id` about `primary_id`, each a Quantity or a Vector with
    its range, as a dict:

    r, v: the place and velocity relative to the primary (in the scene's axes);
    mu: G (M + m); h: r x v (a vector in space, along z in a plane);
    e_vector: (v x h) / mu - r / |r| (in the scene's axes); e: its length;
    energy: eps = v.v/2 - mu/|r|, per unit reduced mass, J/kg;
    identity: 1 + 2 eps h.h / mu^2, which equals e^2 in the Kepler problem;
    verdict: "bound" (eps proven below zero), "unbound" (proven at or above zero), or
    "undecided" (the range of eps straddles zero) (A5.45);
    a: the semi-major axis -mu / (2 eps) where bound, else None.
    """
    primary, body = scene.reading(primary_id), scene.reading(body_id)
    r, v = body.x - primary.x, body.v - primary.v
    mu = _gm(primary) + _gm(body)
    distance = r.magnitude()
    space_r, space_v = in_space(r), in_space(v)
    h = scene.cross(space_r, space_v)  # A1.27: h flips in a left-handed world
    e_space = scene.cross(space_v, h) * (1.0 / mu) - space_r * (1.0 / distance)  # A1.27: e does not
    e_vector = in_plane(e_space, r.axes)
    energy = v.dot(v) * 0.5 - mu * (1.0 / distance)
    identity = Quantity(1.0, DIMENSIONLESS) + energy * h.dot(h) * (2.0 / (mu * mu))
    if energy.upper < 0.0:  # A5.45: bound only where the whole range of eps is below zero
        verdict = "bound"
    elif energy.lower >= 0.0:  # A5.45: unbound where the whole range is at or above zero
        verdict = "unbound"
    else:
        verdict = "undecided"
    a = mu * (-0.5 / energy) if verdict == "bound" else None
    return {
        "r": r,
        "v": v,
        "mu": mu,
        "h": h,
        "e_vector": e_vector,
        "e": e_vector.magnitude(),
        "energy": energy,
        "identity": identity,
        "verdict": verdict,
        "a": a,
        "distance": distance,
    }


def e_from_identity(state):
    """|e| from the energy and the angular momentum, sqrt(1 + 2 eps h^2 / mu^2): the conic the
    two conserved quantities fix (a range cut at zero where rounding takes it below)."""
    found = state["identity"]
    if found.lower < 0.0:
        found = Quantity(0.5 * found.upper, DIMENSIONLESS, 0.5 * found.upper)
    return sqrt(found)
