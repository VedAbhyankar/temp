"""Tier 5 re-opened: a centred planet, its oblateness to degree 2 (A5.46), and its turning
(A5.45). Scenario: Apollo 11's parking orbit, whose node an oblate Earth turns 7.60 degrees a
day (docs/project/plans/mission.md, item 9), and the pad that the Earth's turning carries east."""

import math

import pytest

from mathematics.core.quantity import (
    DIMENSIONLESS,
    METRE,
    METRE_PER_SECOND,
    SECOND,
    Quantity,
    decimal,
)
from mathematics.special import angles
from mathematics.geometry.vector import Vector3, agrees
from mathematics.core.units_dynamics import KILOGRAM
from mathematics.analysis import calculus
from physics.gravitation import oblate
from physics.rotation import nodes
from physics.gravitation.fields import PlanetField
from physics.gravitation.units import EARTH_EQUATORIAL_RADIUS, EARTH_GM, EARTH_J2
from simulation.scene import Scene

DAY = 86400.0
DEGREE = math.pi / 180.0


def _place():
    return Vector3(decimal("4.0e6", METRE), decimal("3.0e6", METRE), decimal("4.5e6", METRE))


def test_the_oblate_pull_is_minus_the_gradient_of_the_degree_2_potential_in_both_formulations():
    field = PlanetField("earth", 3, "potential", centred=True, degree=2)
    by_gradient = -calculus.gradient(lambda x: field.potential_at(x), _place())
    assert agrees(field.field_at(_place()), by_gradient)
    field.formulation = "force"
    by_hand = field.field_at(_place())
    for axis in range(3):  # the two agree within their ranges
        assert abs(by_hand[axis].value - by_gradient[axis].value) <= (
            by_hand[axis].radius + by_gradient[axis].radius
        )
    # J2 turns the pull off the centre: the polar part differs from a sphere's
    sphere = PlanetField("earth", 3, "force", centred=True).field_at(_place())
    assert abs(by_hand[2].value - sphere[2].value) > 1e-3


def test_the_engines_j2_and_equatorial_radius_are_the_figures_iers_prints():
    from simulation.epistemic.data import SIGMAS
    from simulation.datasets import find

    shape = find("EARTH_SHAPE")
    for constant, label in ((EARTH_J2, "IERS 2010: J2"),
                            (EARTH_EQUATORIAL_RADIUS, "IERS 2010: the equatorial radius")):  # fmt: skip
        assert constant.value == shape[label].value.value
        # three sigmas of the record, and one outward step of the value: the radius rounds outward
        sigma = shape[label].sigma.value
        assert SIGMAS * sigma <= constant.radius <= SIGMAS * sigma + 2 * math.ulp(constant.value)


def test_an_oblate_field_needs_a_centred_planet():
    with pytest.raises(ValueError, match="A5.46"):
        PlanetField("earth", 3, centred=False, degree=2)
    with pytest.raises(ValueError, match="A5.46"):
        PlanetField("moon", 3, centred=True, degree=2)
    scene = Scene()
    scene.set_axes(3)
    scene.set_planet("earth")
    with pytest.raises(ValueError, match="A5.46"):
        scene.set_oblateness(2)


def test_the_parking_orbits_node_rate_by_the_formula_is_7_60_degrees_a_day():
    rate = oblate.nodal_rate(
        EARTH_GM,
        decimal("6562.8e3", METRE),
        angles.degrees(decimal("32.52", DIMENSIONLESS)),
        EARTH_J2,
        EARTH_EQUATORIAL_RADIUS,
    )
    assert abs(rate.value * DAY / DEGREE + 7.60) < 0.005
    assert rate.radius * DAY / DEGREE < 0.07  # 8 J2 (a_E/p)^2 of itself


def _parking_orbit(step):
    scene = Scene()
    scene.set_axes(3)
    scene.set_step_size(decimal(step, SECOND))
    scene.set_integrator("velocity verlet")
    scene.set_planet("earth", centred=True)
    scene.set_oblateness(2)
    scene.set_formulation("planet", "force")
    a = decimal("6562.8e3", METRE)
    tilt = angles.degrees(decimal("32.52", DIMENSIONLESS))
    start = Vector3(a, 0.0 * METRE, 0.0 * METRE)
    pull = PlanetField("earth", 3, "force", centred=True, degree=2).field_at(start)
    speed = calculus.sqrt(a * pull.magnitude())  # a circle's speed at the node, v^2 = r |g|
    v = Vector3(0.0 * METRE_PER_SECOND, speed * angles.cos(tilt), speed * angles.sin(tilt))
    body = scene.add_body("Parking orbit", x=start, v=v, mass=decimal("1000", KILOGRAM))
    return scene, body, (start, v), a, tilt


@pytest.mark.slow
def test_a_parking_orbit_node_drifts_7_6_degrees_a_day():
    scene, body, start, a, tilt = _parking_orbit("10")
    scene.stop_when(scene.watch_position(body.id, 0.0 * METRE, axis=2))
    assert scene.run()
    obj = scene.get_object(body.id)
    turn = nodes.read_turn(
        start, (obj.particle.x, obj.particle.v), EARTH_GM, EARTH_J2, EARTH_EQUATORIAL_RADIUS, tilt
    )
    ran = turn / scene.time
    theory = oblate.nodal_rate(EARTH_GM, a, tilt, EARTH_J2, EARTH_EQUATORIAL_RADIUS)
    assert abs(ran.value - theory.value) <= ran.radius + theory.radius  # 3 sigma each
    assert ran.value < 0.0  # westward, the orbit prograde


def test_a_sphere_leaves_the_node_where_it_was():
    scene, body, start, a, tilt = _parking_orbit("10")
    scene.set_oblateness(0)
    for _ in range(20):
        scene.step()
    obj = scene.get_object(body.id)
    turn = nodes.node_turn(nodes.node_line(*start), nodes.node_line(obj.particle.x,
                                                                         obj.particle.v))  # fmt: skip
    assert abs(turn.value) <= turn.radius + 1e-12


def test_a_body_in_orbit_of_a_turning_centred_earth_runs():
    scene, body, _, _, _ = _parking_orbit("10")
    scene.set_planet("earth", turning=True, centred=True)
    scene.step()
    assert scene.planet_spin is not None
    assert abs(scene.planet_angle().value - 7.292115e-5 * 10.0) < 1e-12


def _pad(scene):
    radius = decimal("6373265.8", METRE)  # the WGS 84 ellipsoid at 28.4470 degrees geocentric
    return scene.ground_place(
        angles.degrees(decimal("28.4470", DIMENSIONLESS)),
        angles.degrees(decimal("-80.6041", DIMENSIONLESS)),
        radius - Quantity(6371008.8, METRE),
    )


def test_cape_canaverals_ground_is_carried_east_at_408_metres_a_second():
    scene = Scene()
    scene.set_axes(3)
    scene.set_planet("earth", turning=True, centred=True)
    x, v = _pad(scene)
    assert abs(v.magnitude().value - 408.632) < 0.001  # Omega r cos(latitude)
    assert abs(v.dot(x).value) <= 1e-6  # along the ground, at right angles to the radius
    assert v[2].value == 0.0 and v[0].value > 0.0  # east at 80.6 degrees west: +x, no z


def test_the_turning_frame_reads_a_body_at_rest_on_the_ground_at_rest_with_its_centrifugal_pull():
    scene = Scene()
    scene.set_axes(3)
    scene.set_planet("earth", turning=True, centred=True)
    x, v = _pad(scene)
    pad = scene.add_body("Pad", x=x, v=v, mass=decimal("1", KILOGRAM))
    seen = scene.planet_fixed(pad.id)
    assert seen["v"].magnitude().upper < 1e-3  # carried round, at rest on the ground
    omega = 7.292115e-5
    reach = math.hypot(x[0].value, x[1].value)  # the distance from the axis, r cos(latitude)
    assert abs(seen["centrifugal"].magnitude().value - omega * omega * reach) < 1e-8
    assert seen["Coriolis"].magnitude().upper < 1e-6
