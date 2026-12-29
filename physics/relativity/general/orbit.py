"""The equatorial timelike geodesic of the Schwarzschild metric, as the orbit equation in u = 1/r.

With r_s = 2GM/c^2 and the conserved energy per unit mass E and angular momentum per unit mass L
(A15b.1), the radial equation in φ is

    u'' + u = GM/L^2 + 3GM u^2 / c^2,        u = 1/r, ' = d/dφ.

Its first integral, from the normalisation of the four-velocity, is

    u'^2 = A + B u - u^2 + r_s u^3,   A = (Ê^2 c^2 - c^2)/L^2,  B = 2GM/L^2,  Ê = E/c^2,

whose residual is the energy check of a run. Derivation: docs/notes/tier_notes/tier15b.md, "The orbit
equation". The Sun is spherical and static (A15b.2): the metric is Schwarzschild's, with no J2.

Floats in SI units throughout; the preset carries the Quantities and their ranges.
"""

TIER = (15, "b")  # the tier that introduced this module

from mathematics.geometry.spacetime import C

C_SPEED = float(C.value) if hasattr(C, "value") else float(C)


def coefficients(gm, l_squared, c=C_SPEED):
    """(k, eps, r_s, B) for a GM and L^2 in SI (A15b.1): k = GM/L^2 (1/m), eps = 3GM/c^2 (m),
    r_s = 2GM/c^2 (m), B = 2GM/L^2 (1/m)."""
    if gm <= 0.0 or l_squared <= 0.0:
        raise ValueError("GM and L^2 are above zero (A15b.1)")
    k = gm / l_squared
    rs = 2.0 * gm / (c * c)
    return k, 1.5 * rs, rs, 2.0 * gm / l_squared


def acceleration(u, k, eps):
    """u'' from the orbit equation: -u + k + eps u^2 (A15b.1)."""
    return -u + k + eps * u * u


def first_integral_residual(u, w, big_a, big_b, rs):
    """w^2 - (A + B u - u^2 + r_s u^3), zero on an exact orbit: the energy check (A15b.4)."""
    return w * w - (big_a + big_b * u - u * u + rs * u * u * u)


def perihelion_state(gm, a, e, c=C_SPEED):
    """The perihelion state of the orbit whose Newtonian ellipse has a and e (A15b.1).

    At φ = 0 the orbit is at perihelion: u0 = (1 + e)/p with p = a(1 - e^2), u'(0) = 0, and
    L^2 = GM p, so that the Newtonian ellipse of (a, e) is the first approximation. Returns
    (u0, l_squared, A), with A fixed by the first integral at the start (zero slope)."""
    p = a * (1.0 - e * e)
    u0 = (1.0 + e) / p
    l_squared = gm * p
    k, eps, rs, big_b = coefficients(gm, l_squared, c)
    big_a = -(big_b * u0 - u0 * u0 + rs * u0 * u0 * u0)
    return u0, l_squared, big_a


def rk4_step(u, w, h, k, eps):
    """One classical Runge-Kutta step of y = (u, w), dy/dφ = (w, -u + k + eps u^2).

    Order 4: the global error after a fixed φ-span is C h^4 + O(h^5) (A15b.4)."""
    a1, b1 = w, acceleration(u, k, eps)
    a2, b2 = w + 0.5 * h * b1, acceleration(u + 0.5 * h * a1, k, eps)
    a3, b3 = w + 0.5 * h * b2, acceleration(u + 0.5 * h * a2, k, eps)
    a4, b4 = w + h * b3, acceleration(u + h * a3, k, eps)
    un = u + (h / 6.0) * (a1 + 2.0 * a2 + 2.0 * a3 + a4)
    wn = w + (h / 6.0) * (b1 + 2.0 * b2 + 2.0 * b3 + b4)
    return un, wn


TEST_PARTICLE_RATIO = 1e-6  # A15b.1: the orbiting body's GM over the central body's, below this


def check_test_particle(body_gm, central_gm):
    """A15b.1: the orbiting body is a test particle, its GM a small fraction of the Sun's.

    Mercury's GM over the Sun's is 1.7 × 10^-7, under the bound; the bound's effect on the
    perihelion is that fraction of the advance, about 10^-7 of 43″ a century. Returns the ratio."""
    ratio = body_gm / central_gm
    if not 0.0 <= ratio < TEST_PARTICLE_RATIO:  # A15b.1: the test particle's mass is neglected
        raise ValueError("the orbiting body is a test particle: GM / GM_central below 1e-6 (A15b.1)")
    return ratio
