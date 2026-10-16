"""The families of prescribed paths the sandbox offers (A1.20, A1.25), each from two numbers: a radius and a rate.

Every family takes the radius R in metres and the rate ω in radians per second, and the rest is chosen from them as
stated here (these choices belong to the sandbox):

    circle         a circle of radius R at the rate ω;
    spun-up wheel  a circle of radius R whose rate grows at a quarter of ω each second (chosen);
    cycloid        a point on the rim of a wheel of radius R rolling at the rate ω, its centre moving at R ω;
    S-bend         a road swinging with amplitude R, along at speed R ω, with wavenumber 1/R, so its phase is ω t;
    helix          a helix of radius R at the rate ω, climbing at R ω / 4 (chosen).

The paths are the engine's (engine/tier1_vectors); the helix is in three axes and the plane's scene refuses it.
"""

from engine.tier0_kinematics_scalar.quantity import DIMENSIONLESS, METRE, SECOND, Quantity, decimal
from engine.tier1_vectors import curvilinear
from engine.tier1_vectors.helix import helix
from engine.tier1_vectors.vector import Vector2

FAMILIES = ("circle", "spun-up wheel", "cycloid", "S-bend", "helix")
PER_SECOND = SECOND**-1


def family_path(family, radius, rate):
    """The engine's Path of `family`, with radius R (metres) and rate ω (radians per second), each a quantity."""
    origin = Vector2(0.0 * METRE, 0.0 * METRE)
    if family == "circle":
        return curvilinear.circle(origin, radius, Quantity(0.0), rate)
    if family == "spun-up wheel":
        quarter = decimal("0.25", DIMENSIONLESS) * rate / SECOND  # rad/s² : the rate grows a quarter per second
        return curvilinear.circle(origin, radius, Quantity(0.0), rate, quarter)
    if family == "cycloid":
        return curvilinear.cycloid(origin, radius, rate)
    if family == "S-bend":
        speed = radius * rate
        return curvilinear.sine(origin, speed, radius, decimal("1", DIMENSIONLESS) / radius)
    if family == "helix":
        return helix(radius, rate, radius * rate * decimal("0.25", DIMENSIONLESS))
    raise ValueError(f"the sandbox offers the paths {FAMILIES}, not {family!r} (A1.20)")


def add_typed(scene, name, family, radius, rate):
    """Add to `scene` the path of `family` typed as a radius in metres and a rate in radians per second (A1.25).

    The body on it is read at the scene's clock; the pole is the origin. Returns the name the path is given.
    """
    path = family_path(family, decimal(radius.strip(), METRE), decimal(rate.strip(), PER_SECOND))
    scene.add_path(name, path, pole=Vector2(0.0 * METRE, 0.0 * METRE))
    return name
