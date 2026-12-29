"""Turning coordinates: places named in axes that turn, read as places of the inertial frame.

The scene steps in its own inertial frame (A2.10). A system may still be described in
coordinates that turn, a turntable's or the ground of a turning planet's: its places y are
given in the turning axes, and the inertial places are

    x = y_1 e_1(t) + y_2 e_2(t) + ...,

e_k(t) the turning axes as the inertial frame sees them. T = sum 1/2 m x_dot . x_dot is
then written from x, as from any places, and the Coriolis and centrifugal terms come out of
L with no force typed (A10.12). The proof: x_dot = sum y_dot_k e_k + sum y_k e_k_dot and
e_k_dot = Omega x e_k, so x_dot = R (y_dot + Omega x y), whose square holds the three terms
1/2 m |y_dot|^2, m y_dot . (Omega x y) and 1/2 m |Omega x y|^2; Euler and Lagrange turn the
second into the Coriolis force -2 m Omega x y_dot and the third into the centrifugal force
-m Omega x (Omega x y). The derivation, whole: docs/notes/tier_notes/tier10.md, "Turning
coordinates".

A planet's ground: x east, y up, z north at latitude phi, the planet's centre R below the
origin, the planet turning at Omega about its polar axis. Its axes, in the frame fixed to
the stars with Z along the pole and the ground's meridian at angle alpha = Omega t from X:

    up    = (cos phi cos alpha, cos phi sin alpha, sin phi)
    east  = (-sin alpha, cos alpha, 0)
    north = (-sin phi cos alpha, -sin phi sin alpha, cos phi)

and a place y = (e, u, n) of the ground is (R + u) up + e east + n north from the centre.
U is the planet's pull at |x|, which no turning changes, so it is read from y directly
(A5.27, A5.30).

The latitude a place is stated at is geodetic, the angle of the ellipsoid's normal with the
equator's plane, which the plumb line follows to within the local deflection of the vertical,
a few seconds of arc, left out here: the scene reads it as the plumb line's latitude. The phi
above is the geocentric latitude of the origin on the sphere, the angle of its radius. They
differ because the plumb line hangs along the pull less the centrifugal share. In the
meridian plane, with s outward from the axis and z along it, the pull at the ground is
-g (cos phi, sin phi), g = G M / R^2, and the centrifugal pull is Omega^2 R cos phi (1, 0),
so the plumb line points along -((g - Omega^2 R) cos phi, g sin phi):

    tan phi_plumb = tan phi / (1 - q),   q = Omega^2 R / g = Omega^2 R^3 / (G M).

On the Earth q = 0.00344980, and at the Pantheon's 48.8462 degrees N the sphere's origin lies
at 48.748068 degrees, 0.098132 degrees nearer the equator. The real Earth's flattening is left
out of the sphere: on the IERS 2010 ellipsoid, 1/f = 298.25642 +/- 0.00001 (IERS Conventions
2010, table 1.1; simulation/datasets/constants.py), tan phi = (1 - f)^2 tan phi_plumb puts the
geocentric latitude there 0.190778 degrees below the plumb's, 1.94 times the sphere's gap: the
rest is the equatorial bulge's own pull, which the sphere has not. Every effect of the turning
on a swing or a fall near the ground goes, to first order, by Omega's share along the vertical
and across it, so the sphere is placed where its vertical matches the stated one (A10.12).
Derivation: docs/notes/tier_notes/tier10.md, "The plumb line's latitude".
"""

TIER = (10, "")  # the tier that introduced this module

from mathematics.core.numbers import cos, sin, sqrt, vector


def turning(places, rate):
    """Places given in plane axes turning at the parameter named `rate` about the axis out of
    the plane, as inertial places: x = y_1 (cos Omega t, sin Omega t) + y_2 (-sin, cos) (A10.12)."""

    def inertial(q, t, p):
        angle = getattr(p, rate) * t
        c, s = cos(angle), sin(angle)
        first, second = vector(c, s), vector(-s, c)  # A10.12: the turning axes, inertially
        return [y[0] * first + y[1] * second for y in places(q, t, p)]

    return inertial


def on_turning_planet(places, rate="spin", latitude="latitude", radius="radius", gm="gm"):
    """Places given in the ground's axes (east, up, north) of a planet turning at the
    parameter `rate`, at the plumb line's latitude, the parameter `latitude`, as places from
    its centre in the frame fixed to the stars (A10.12, A5.30). The origin sits at the
    geocentric latitude whose plumb line points there: tan phi = (1 - q) tan phi_plumb."""

    def inertial(q, t, p):
        alpha, plumb, r = getattr(p, rate) * t, getattr(p, latitude), getattr(p, radius)
        spin = getattr(p, rate)
        level = 1.0 - spin * spin * r * r * r / getattr(p, gm)  # A10.12: 1 - q, plumb to radius
        cpl, spl = cos(plumb), level * sin(plumb)
        across = sqrt(cpl * cpl + spl * spl)  # A10.12: tan phi = (1 - q) tan phi_plumb
        ca, sa, cp, sp = cos(alpha), sin(alpha), cpl / across, spl / across
        zero = 0.0 * ca
        up = vector(cp * ca, cp * sa, sp)  # A10.12: the ground's axes, as the stars see them
        east = vector(-sa, ca, zero)
        north = vector(-(sp * ca), -(sp * sa), cp)
        return [(r + y[1]) * up + y[0] * east + y[2] * north for y in places(q, t, p)]

    return inertial
