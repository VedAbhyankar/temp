"""Tier 4, re-opened: a contact decided inside the step (A4.4, A4.9, A5.47).

A shot falling onto the Earth under the Earth's pull, with the scene's collisions on, lands: the
step whose end would lie inside the Earth's radius is a contact, taken from a state the pull never
reaches inside, and logged with its moment and each body's place (docs/project/plans/
contact_in_step.md). With collisions off, A5.47 refuses as before.

The reference landing is a float RK4 of the two-body problem with a 1 ms step: a non-rigorous
check of the ranges alone (its own error, about h^4 of the motion's scale, is far below the ranges).
"""

import math

import pytest

from mathematics.quantity import METRE, METRE_PER_SECOND, SECOND, decimal
from mathematics.vector import Vector2
from mathematics.units_dynamics import KILOGRAM
from physics.gravitation.fields import G
from simulation.scene import Scene

EARTH_MASS, EARTH_RADIUS, SHOT_RADIUS = 5.972e24, 6371000.0, 0.1


def _cannon(speed, collisions="stick", step="0.5"):
    """Newton's cannon: the Earth with its radius, one shot of radius 0.1 m, 100 km up."""
    scene = Scene()
    scene.set_axes(2)
    scene.set_step_size(decimal(step, SECOND))
    scene.set_integrator("velocity verlet")
    scene.set_gravitation(True)
    if collisions is not None:
        scene.set_collisions(collisions)
    earth = scene.add_body(
        "Earth",
        x=Vector2(0.0 * METRE, 0.0 * METRE),
        v=Vector2(0.0 * METRE_PER_SECOND, 0.0 * METRE_PER_SECOND),
        mass=decimal("5.972e24", KILOGRAM),
        radius=decimal("6371000", METRE),
    )
    shot = scene.add_body(
        f"Shot at {speed} m/s",
        x=Vector2(0.0 * METRE, decimal("6471000", METRE)),
        v=Vector2(decimal(speed, METRE_PER_SECOND), 0.0 * METRE_PER_SECOND),
        mass=decimal("1", KILOGRAM),
        radius=decimal("0.1", METRE),
    )
    return scene, earth, shot


def _reference_landing(speed, h=1e-3):
    """(t, shot's x, shot's y, Earth's x, Earth's y) where the centres first lie R + r apart:
    a float RK4 of the relative motion d'' = -G (M + m) d / |d|^3, the centre of mass moving
    at m v0 / (M + m), the crossing found by linear interpolation."""
    mu, m = G.value * (EARTH_MASS + 1.0), 1.0
    reach = EARTH_RADIUS + SHOT_RADIUS

    def f(s):
        x, y, vx, vy = s
        r3 = (x * x + y * y) ** 1.5
        return (vx, vy, -mu * x / r3, -mu * y / r3)

    s, t = (0.0, 6471000.0, float(speed), 0.0), 0.0
    while True:
        k1 = f(s)
        k2 = f(tuple(a + 0.5 * h * b for a, b in zip(s, k1)))
        k3 = f(tuple(a + 0.5 * h * b for a, b in zip(s, k2)))
        k4 = f(tuple(a + h * b for a, b in zip(s, k3)))
        n = tuple(a + h / 6 * (b + 2 * c + 2 * d + e) for a, b, c, d, e in zip(s, k1, k2, k3, k4))
        r0, r1 = math.hypot(s[0], s[1]), math.hypot(n[0], n[1])
        if r1 <= reach:
            w = (r0 - reach) / (r0 - r1)
            dx, dy = (a + w * (b - a) for a, b in zip(s[:2], n[:2]))
            share, when = m / (EARTH_MASS + m), t + w * h
            centre = (share * speed * when, 6471000.0 * share)  # the centre of mass, moving
            earth = (centre[0] - share * dx, centre[1] - share * dy)
            return when, earth[0] + dx, earth[1] + dy, earth[0], earth[1]
        s, t = n, t + h


def _holds(q, value):
    return q.lower <= value <= q.upper


def test_the_3_km_s_shot_lands_with_its_moment_and_place_logged_within_their_ranges():
    scene, earth, shot = _cannon("3000")
    scene.run(limit=decimal("200", SECOND))
    found = scene.collisions()
    assert len(found) == 1
    contact = found[0]
    assert contact.kind == "stick"
    t, sx, sy, ex, ey = _reference_landing(3000)
    early, late = contact.moment
    assert early.lower <= t <= late.upper  # the moment's range holds the reference landing
    assert late.upper - early.lower < 0.05  # within a tenth of the step
    places = dict(zip(contact.object_ids, contact.places))
    assert _holds(places[shot.id][0], sx) and _holds(places[shot.id][1], sy)
    assert _holds(places[earth.id][0], ex) and _holds(places[earth.id][1], ey)
    assert places[shot.id][0].radius < 50.0 and places[shot.id][1].radius < 50.0  # the moment's
    # range (about 15 ms) times the landing speed, as `_halving_cap` leaves it here (K = 0)


def test_the_landed_shot_rests_on_the_surface_for_100_s_with_no_refusal():
    scene, earth, shot = _cannon("3000")
    scene.run(limit=decimal("160", SECOND))
    assert len(scene.collisions()) == 1
    scene.run(limit=decimal("260", SECOND))  # 100 s on the surface, under the pull
    assert len(scene.collisions()) == 1  # a stuck pair is one body: no second contact
    gap = (shot.particle.x - earth.particle.x).magnitude()
    assert gap.lower <= EARTH_RADIUS + SHOT_RADIUS <= gap.upper  # on the surface
    assert gap.radius < 100.0  # the two contact places' ranges, carried at one velocity


def test_with_collisions_off_the_same_run_is_refused_by_a5_47():
    scene, _, _ = _cannon("3000", collisions=None)
    with pytest.raises(ValueError, match="A5.47"):
        scene.run(limit=decimal("200", SECOND))
    assert scene.collisions() == []


def test_the_7_9_km_s_shot_completes_an_orbit_with_no_contact():
    scene, _, _ = _cannon("7900", step="5")
    assert scene.run(limit=decimal("5300", SECOND)) is False
    assert scene.time.value >= 5290.0
    assert scene.collisions() == []
