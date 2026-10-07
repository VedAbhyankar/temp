"""Tier 10 - turning coordinates (A10.12): the scene's frame stays inertial, and a system
named in the axes of a turntable or of a turning planet's ground gets its Coriolis and
centrifugal terms from L, with no force typed.

Foucault's pendulum as it hung in the Pantheon (67 m, 28 kg, 48.8462 degrees N) turns its
plane clockwise at the sine law, Omega sin phi_a, phi_a the latitude of the plumb line, the
latitude as the place states it, less Airy's turning of the slight ellipse a release from
rest makes, (3/8) Omega sin phi_a a^2 / L^2: 11.3166 degrees an hour. A body dropped 20 m at
Paris lands (2 sqrt 2 / 3) Omega cos phi_a h^(3/2) / sqrt(g) east of the plumb line,
1.2923 mm. The Lagrange points of the Sun and Jupiter, in axes turning
with them, are equilibria of U_eff, L4 proven at 60 degrees from Jupiter.

Derivations: docs/tier_notes/tier10.md, "Turning coordinates".
"""

import math

from engine.tier10_analytical import catalog, integrators, modes
from engine.tier10_analytical.coordinates import State
from simulation.datasets import find

OMEGA = 7.292115e-5  # the Earth's sidereal rate, rad/s (IERS 2010), A5.30
GM, R = 3.986004418e14, 6371008.8
PHI_A = 0.8525270170876542  # 48.8462 degrees N, the Pantheon's plumb line (geodetic) latitude
# The sphere's origin: tan phi = (1 - q) tan phi_a, q = Omega^2 R^3 / G M (A10.12)
PHI = math.atan((1.0 - OMEGA**2 * R**3 / GM) * math.tan(PHI_A))


def _plumb():
    """The plumb line's tilt from the radius at the sphere's latitude phi, toward the equator:
    tan delta = Omega^2 R sin phi cos phi / (g - Omega^2 R cos^2 phi), and g there, along it."""
    g = GM / R**2
    across = OMEGA**2 * R * math.sin(PHI) * math.cos(PHI)
    down = g - OMEGA**2 * R * math.cos(PHI) ** 2
    return math.atan2(across, down), math.hypot(across, down)


def test_the_sphere_stands_where_its_plumb_line_points_to_the_stated_latitude():
    """The stated 48.8462 degrees is the plumb line's; the sphere's origin lies at the geocentric
    48.748068 degrees, whose plumb line, tilted delta = 0.098132 degrees toward the equator,
    points there (A10.12). The IERS 2010 ellipsoid's geocentric latitude, 0.190778 degrees
    below, is the flattening's and is left out of the sphere."""
    delta, _ = _plumb()
    assert abs(PHI + delta - PHI_A) < 1e-15
    assert abs(math.degrees(PHI) - 48.748068) < 1e-6
    assert abs(math.degrees(delta) - 0.098132) < 1e-6
    flattening = 1.0 / find("GRAVITATION")["Earth's inverse flattening, 1/f"].value.value
    geocentric = math.atan((1.0 - flattening) ** 2 * math.tan(PHI_A))
    assert abs(math.degrees(PHI_A - geocentric) - 0.190778) < 1e-6


def _extremes(system, start, dt, span):
    """Each turning point of the swing, where the distance from the bottom is greatest, on the
    parabola through the three samples about it."""
    found, history, state = [], [], start
    for _ in range(int(span / dt)):
        state = integrators.rk4(system, state, dt)
        history.append((state.t, list(state.q), math.hypot(*state.q)))
        if len(history) >= 3 and history[-2][2] >= max(history[-1][2], history[-3][2]):
            (_, qa, ra), (tb, qb, rb), (_, qc, rc) = history[-3:]
            u = 0.5 * (ra - rc) / (ra - 2.0 * rb + rc)
            q = [b + u * (c - a) / 2 + u * u * (a - 2 * b + c) / 2 for a, b, c in zip(qa, qb, qc)]
            found.append((tb + u * dt, q))
    return found


def _plane_rate(extremes):
    """The slope of the swing's direction (from one turning point to the next) in time, by
    least squares, in rad/s; negative is clockwise seen from above."""
    times, angles = [], []
    for (t1, q1), (t2, q2) in zip(extremes, extremes[1:]):
        times.append(0.5 * (t1 + t2))
        angles.append(math.atan2(q2[1] - q1[1], q2[0] - q1[0]))
    angles = [(a - angles[0] + math.pi / 2) % math.pi - math.pi / 2 for a in angles]
    mt, ma = sum(times) / len(times), sum(angles) / len(angles)
    rise = sum((t - mt) * (a - ma) for t, a in zip(times, angles))
    return rise / sum((t - mt) ** 2 for t in times)


def test_foucaults_plane_turns_at_the_sine_law_with_the_plumb_line_and_airys_ellipse_counted():
    """Released 3 m east of the bottom, from rest on the ground. The sine law gives 11.3251
    degrees an hour at the plumb line's latitude, the stated one; the sphere's geocentric
    latitude alone would give 11.3081, 0.150% less, the share delta cot phi the plumb line's
    tilt adds back. A release from rest on the turning ground carries the stars' angular
    momentum m Omega sin phi_a a^2, an ellipse of minor axis b = Omega sin phi_a a / omega,
    whose own apses turn the other way at (3/8) omega a b / L^2, 0.0752% of the sine law:
    11.3166 degrees an hour. Neglected: (a/L)^4 = 4e-6 and delta^2 = 3e-6 of the rate, and
    (Omega / omega)^2 = 2e-8; the fit of seven directions, sampled at 0.02 s and placed on
    parabolas, is below 1e-6, so 1e-5 of the rate bounds the difference."""
    system = catalog.foucault_pendulum()
    delta, _ = _plumb()
    a, length = 3.0, 67.0
    expected = -OMEGA * math.sin(PHI + delta) * (1.0 - 3.0 / 8.0 * (a / length) ** 2)
    assert abs(math.degrees(-expected) * 3600 - 11.3166) < 1e-4  # degrees an hour
    rate = _plane_rate(_extremes(system, State([a, 0.0], [0.0, 0.0], 0.0), 0.02, 70.0))
    assert abs(rate / expected - 1.0) < 1e-5
    sine_law = math.degrees(OMEGA * math.sin(PHI_A)) * 3600
    assert abs(sine_law - 11.3251) < 1e-4  # the plan's figure, degrees an hour
    assert abs(rate / (-OMEGA * math.sin(PHI_A)) - 1.0) > 5e-4  # Airy's share is seen
    assert abs(rate / (-OMEGA * math.sin(PHI)) - 1.0) > 5e-4  # and the plumb line's


def test_a_body_dropped_20_m_at_paris_lands_east_of_the_plumb_line_by_1_29_mm():
    """x = (1/3) Omega cos phi_a g t^3, t = sqrt(2 h / g): Coriolis's force from L, 1.2923 mm.
    The plumb line's latitude phi_a enters because the southward drift along it is turned east
    by Omega's vertical part: a share delta tan phi = 0.196% less than at the sphere's phi. Neglected: the
    pull's fall with height, 2 h / R = 6e-6, and (Omega t)^2 = 2e-8; the run at 1 ms agrees
    with the run at 0.5 ms within 1e-9 m, so 2e-5 of the drift bounds the difference."""
    delta, g = _plumb()
    h = 20.0
    expected = 2.0 * math.sqrt(2.0) / 3.0 * OMEGA * math.cos(PHI + delta) * h**1.5 / math.sqrt(g)
    landed = []
    for dt in (1e-3, 5e-4):
        system, state = catalog.eastward_fall(), State([0.0, h, 0.0], [0.0, 0.0, 0.0], 0.0)
        while True:
            after = integrators.rk4(system, state, dt)
            if after.q[1] <= 0.0:
                share = state.q[1] / (state.q[1] - after.q[1])
                landed.append([x + share * (y - x) for x, y in zip(state.q, after.q)])
                break
            state = after
    assert abs(landed[0][0] - landed[1][0]) < 1e-9
    assert abs(landed[0][0] / expected - 1.0) < 2e-5
    assert abs(landed[0][0] - 1.2923e-3) < 1e-7
    assert abs(landed[0][2] + h * math.tan(delta)) < 1e-5  # south along the plumb line


def test_the_sun_and_jupiters_l4_is_proven_at_60_degrees_from_jupiter():
    """In axes turning with the Sun and Jupiter, U_eff = U - 1/2 m Omega^2 |y|^2 is stationary
    where the body sits at Jupiter's distance a from both: the equilateral triangle. The
    equilibrium is proven by Krawczyk's test in a box; its angle seen from the Sun is 60
    degrees within 1e-9 degree."""
    system = catalog.sun_and_jupiter()
    a = system.parameters["distance"].value
    mu = system.parameters["share"].value
    found = modes.equilibrium(system, [(0.5 - mu) * a, math.sqrt(3.0) / 2.0 * a])
    assert all(x.radius < 1.0 for x in found)  # within a metre at 7.8e11 m
    angle = math.degrees(math.atan2(found[1].value, found[0].value + mu * a))
    assert abs(angle - 60.0) < 1e-9
