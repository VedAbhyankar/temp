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
-m Omega x (Omega x y). The derivation, whole: docs/tier_notes/tier10.md, "Turning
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
"""

from engine.tier10_analytical.numbers import cos, sin, vector


def turning(places, rate):
    """Places given in plane axes turning at the parameter named `rate` about the axis out of
    the plane, as inertial places: x = y_1 (cos Omega t, sin Omega t) + y_2 (-sin, cos) (A10.12)."""

    def inertial(q, t, p):
        angle = getattr(p, rate) * t
        c, s = cos(angle), sin(angle)
        first, second = vector(c, s), vector(-s, c)  # A10.12: the turning axes, inertially
        return [y[0] * first + y[1] * second for y in places(q, t, p)]

    return inertial


def on_turning_planet(places, rate="spin", latitude="latitude", radius="radius"):
    """Places given in the ground's axes (east, up, north) of a planet turning at the
    parameter `rate`, at the parameter `latitude`, as places from its centre in the frame
    fixed to the stars (A10.12, A5.30)."""

    def inertial(q, t, p):
        alpha, phi = getattr(p, rate) * t, getattr(p, latitude)
        ca, sa, cp, sp = cos(alpha), sin(alpha), cos(phi), sin(phi)
        zero = 0.0 * ca
        up = vector(cp * ca, cp * sa, sp)  # A10.12: the ground's axes, as the stars see them
        east = vector(-sa, ca, zero)
        north = vector(-(sp * ca), -(sp * sa), cp)
        r = getattr(p, radius)
        return [(r + y[1]) * up + y[0] * east + y[2] * north for y in places(q, t, p)]

    return inertial
