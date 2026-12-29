"""Tier 5, re-opening 16 - a body's pull from a body with a radius, inside its surface (A5.47).

Newton's shell theorem (Principia, Book I, Section XII, Props. 70-73): a uniform sphere pulls a
body outside it as if its mass were at the centre, G M / r^2, and a body inside it by the mass
within its place, falling linearly to zero at the centre. The point-mass pull is therefore wrong
inside a body's radius, and a scene refuses a body whose place may lie there (A5.47), unless the
scene bends A5.47.
"""

import pytest

from mathematics.core.quantity import METRE, METRE_PER_SECOND, SECOND, decimal
from mathematics.geometry.vector import Vector2
from mathematics.core.units_dynamics import KILOGRAM
from simulation.scene import Scene

EARTH_MASS = "5.972e24"
EARTH_RADIUS = "6371000"


def _earth_scene(*, radius=EARTH_RADIUS, step="0.5"):
    scene = Scene()
    scene.set_axes(2)
    scene.set_step_size(decimal(step, SECOND))
    scene.set_integrator("velocity verlet")
    scene.set_gravitation(True)
    scene.add_body(
        "Earth",
        x=Vector2(0.0 * METRE, 0.0 * METRE),
        v=Vector2(0.0 * METRE_PER_SECOND, 0.0 * METRE_PER_SECOND),
        mass=decimal(EARTH_MASS, KILOGRAM),
        radius=None if radius is None else decimal(radius, METRE),
    )
    return scene


def _shot(scene, speed, height):
    return scene.add_body(
        f"Shot at {speed} m/s",
        x=Vector2(0.0 * METRE, decimal(height, METRE)),
        v=Vector2(decimal(speed, METRE_PER_SECOND), 0.0 * METRE_PER_SECOND),
        mass=decimal("1", KILOGRAM),
    )


def test_a_shot_fired_at_3_km_s_from_100_km_up_is_refused_when_it_reaches_the_surface():
    scene = _earth_scene()
    _shot(scene, "3000", "6471000")  # 100 km above the Earth's mean radius
    with pytest.raises(ValueError, match="A5.47") as refusal:
        scene.run(limit=decimal("3000", SECOND))
    message = str(refusal.value)
    assert "Shot at 3000 m/s" in message and "Earth" in message  # both bodies named
    assert "6.371e+06" in message  # the radius, as the scene holds it
    assert "A5.47" in message


def test_a_circular_orbit_at_7_9_km_s_runs_a_full_period_with_no_refusal():
    scene = _earth_scene(step="5")
    _shot(scene, "7900", "6471000")  # 100 km above the surface, near circular
    # T = 2 pi sqrt(a^3 / G M) with a = 6558 km (e = 0.013): about 5290 s
    assert scene.run(limit=decimal("5300", SECOND)) is False
    assert scene.time.value >= 5290.0  # reached the period, and was never refused


def test_a_body_with_no_radius_is_a_point_and_is_never_refused():
    scene = _earth_scene(radius=None)
    _shot(scene, "3000", "6471000")
    scene.run(limit=decimal("400", SECOND))  # no refusal, however far it falls
    assert scene.time.value > 0.0


def test_a_scene_that_bends_a5_47_may_let_a_body_lie_inside_a_radius():
    scene = _earth_scene()
    scene.bend("A5.47", True)  # the scene has said otherwise: the point-mass pull is taken
    _shot(scene, "3000", "6471000")
    scene.run(limit=decimal("1200", SECOND))  # no refusal inside the surface
    assert scene.bends() == {"A5.47": True}


def test_a5_47_is_in_the_registry_with_its_limit_and_its_enforcing_code():
    from physics.assumptions import ASSUMPTIONS

    found = {a.id: a for a in ASSUMPTIONS}["A5.47"]
    assert "r >= R" in found.statement or "outside" in found.statement
    assert any("Gravitation.forces" in name for name in found.enforced_by)
