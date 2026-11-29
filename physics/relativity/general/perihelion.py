"""The perihelia of a Schwarzschild orbit, its advance per orbit and per century, and the error of the
run (A15b.1, A15b.4).

A perihelion is a maximum of u = 1/r: the slope w = du/dφ passes from positive to not positive.
The crossing is placed by the cubic Hermite interpolant of w over the step, whose end slopes are
the orbit equation's own u'' = w', so the placement's error is O(h^4) (Hermite's interpolation
theorem). The advance per orbit is the mean of the successive perihelia's angles less 2π.

The error of the run is declared by step doubling: with Δ(h) the advance per orbit at step h and
Δ(h/2) at h/2, the RK4 global error of Δ(h/2) is estimated by (Δ(h/2) - Δ(h))/(2^4 - 1). That is an
estimate, labelled as such (A15b.4); the numbers the preset states carry it beside the closed form.

Derivation: docs/notes/tier_notes/tier15b.md, "The perihelion, and the run's error".
"""

TIER = (15, "b")  # the tier that introduced this module

import math

from physics.relativity.general import orbit

TWO_PI = 2.0 * math.pi
ARCSECONDS_PER_RADIAN = 206264.80624709636
JULIAN_CENTURY = 36525.0 * 86400.0  # seconds, as the astronomers' century (Clemence 1947)
RK4_ORDER = 4


def _hermite_crossing(w0, w1, s0, s1, h):
    """The fraction s in (0, 1) where the cubic Hermite interpolant of w over one step of h has
    its root, given w(0) = w0 > 0 >= w(1) = w1 and the end slopes s0, s1 = w' (A15b.4)."""
    lo, hi = 0.0, 1.0
    for _ in range(80):
        mid = 0.5 * (lo + hi)
        t2 = mid * mid
        t3 = t2 * mid
        value = ((2 * t3 - 3 * t2 + 1) * w0 + (t3 - 2 * t2 + mid) * h * s0
                 + (-2 * t3 + 3 * t2) * w1 + (t3 - t2) * h * s1)  # fmt: skip
        if value > 0.0:
            lo = mid
        else:
            hi = mid
    return 0.5 * (lo + hi)


def run(gm, a, e, orbits, steps_per_orbit, c=orbit.C_SPEED, relativistic=True):
    """The perihelia of the orbit over `orbits` revolutions, from the perihelion state of (a, e).

    Returns (angles, residual): the perihelia's φ in radians, starting with φ = 0, and the largest
    residual of the first integral over the run, relative to u'^2 (its energy check, A15b.4).
    relativistic=False takes the Newtonian twin: no 3GM u^2/c^2 term and no r_s, a closed ellipse.
    """
    if steps_per_orbit < 2 or orbits < 1:
        raise ValueError("a run has at least one orbit of two steps (A15b.4)")
    u, l_squared, big_a = orbit.perihelion_state(gm, a, e, c)
    k, eps, rs, big_b = orbit.coefficients(gm, l_squared, c)
    if not relativistic:
        eps, rs = 0.0, 0.0
        big_a = -(big_b * u - u * u)  # the Newtonian first integral: w^2 = A + B u - u^2
    h = TWO_PI / steps_per_orbit
    w = 0.0
    angles = [0.0]
    worst = 0.0
    # Half a revolution past the last orbit, so the last perihelion (advanced by Δ, so just past
    # 2πN) lies inside the run and is detected.
    for i in range(int(round((orbits + 0.5) * steps_per_orbit))):
        un, wn = orbit.rk4_step(u, w, h, k, eps)
        if w > 0.0 >= wn:
            s = _hermite_crossing(w, wn, orbit.acceleration(u, k, eps),
                                  orbit.acceleration(un, k, eps), h)  # fmt: skip
            angles.append(i * h + s * h)
        u, w = un, wn
        scale = max(abs(w * w), abs(big_a), 1e-300)
        worst = max(worst, abs(orbit.first_integral_residual(u, w, big_a, big_b, rs)) / scale)
    return angles, worst


def advance_per_orbit(angles):
    """The mean advance of the perihelion per orbit, in radians: the perihelia's spacing less 2π."""
    if len(angles) < 2:
        raise ValueError("an advance needs two perihelia (A15b.4)")
    spacing = (angles[-1] - angles[0]) / (len(angles) - 1)
    return spacing - TWO_PI


def closed_form_per_orbit(gm, a, e, c=orbit.C_SPEED):
    """The first-order advance per orbit, 6πGM/(c^2 a(1-e^2)) (Einstein 1915; Weinberg 1972, §8.7)."""
    return 6.0 * math.pi * gm / (c * c * a * (1.0 - e * e))


def orbits_per_century(gm, a):
    """Revolutions in a Julian century of the Newtonian period 2π √(a^3/GM)."""
    period = TWO_PI * math.sqrt(a ** 3 / gm)
    return JULIAN_CENTURY / period


def per_century_arcseconds(per_orbit_radians, gm, a):
    """A per-orbit advance, in radians, as arcseconds a century."""
    return per_orbit_radians * orbits_per_century(gm, a) * ARCSECONDS_PER_RADIAN


def advance_per_century_arcseconds(gm, a, e, c=orbit.C_SPEED, steps_per_orbit=2000, orbits=None):
    """The run's advance of the perihelion, arcseconds a century, from `orbits` revolutions (by
    default one century's worth, 415 for Mercury's a) at `steps_per_orbit` RK4 steps a revolution.
    """
    if orbits is None:
        orbits = max(2, round(orbits_per_century(gm, a)))
    angles, _ = run(gm, a, e, orbits, steps_per_orbit, c)
    return per_century_arcseconds(advance_per_orbit(angles), gm, a)


def step_doubling(gm, a, e, c=orbit.C_SPEED, steps_per_orbit=2000, orbits=None):
    """The run at h and at h/2, both per century, and their estimate of the error of h/2:
    (Δ(h/2), (Δ(h/2) - Δ(h)) / (2^4 - 1)), arcseconds a century (A15b.4: labelled an estimate)."""
    if orbits is None:
        orbits = max(2, round(orbits_per_century(gm, a)))
    coarse = advance_per_century_arcseconds(gm, a, e, c, steps_per_orbit, orbits)
    fine = advance_per_century_arcseconds(gm, a, e, c, 2 * steps_per_orbit, orbits)
    return fine, (fine - coarse) / (2 ** RK4_ORDER - 1)


SUN_ASPHERICITY_ARCSECONDS = (0.010, 0.02)  # Clemence (1947), Table 2: the Sun's quadrupole, mean and ±


def sun_quadrupole_bound():
    """A15b.2: the Sun's oblateness (J2 neglected) moves the perihelion by at most 0.03″ a century.

    Clemence's own row for the Sun's asphericity, 0.010 ± 0.02 a century (Table 2 of 1947, as
    Berche and Medina print it), bounds it by |0.010| + 0.02 = 0.03 arcseconds a century. The
    bound is the record's; a derivation from J2 is left for a later task. A15b.2 states it."""
    mean, sigma = SUN_ASPHERICITY_ARCSECONDS
    return abs(mean) + sigma
