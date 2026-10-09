"""Tier 9 re-opened: air drag that grows with the square of the speed (A9.27, A9.28).

A sphere falling through still air feels F = -(1/2) rho C_d A |v| v, a scalar times its
velocity. Falling from rest in a pull g it approaches the terminal speed
v_t = sqrt(2 m g / (rho C_d A)) along v = v_t tanh(g t / v_t); the run keeps to that closed
form within the ranges the closed form declares. Below Re = 10^3 or above 2 x 10^5 the drag
coefficient of a sphere is not near constant, and the run flags the span and keeps running.
"""

import math

from registry_checks import missing_tests, numbered, uncited_enforcers

from engine.tier0_kinematics_scalar.quantity import (
    DIMENSIONLESS,
    METRE,
    METRE_PER_SECOND,
    SECOND,
    decimal,
)
from engine.tier1_vectors.vector import Vector2
from engine.tier2_dynamics.units import KILOGRAM, NEWTON
from engine.tier9_oscillation import air_drag
from engine.tier9_oscillation.assumptions import ASSUMPTIONS
from engine.tier9_oscillation.units import DENSITY, VISCOSITY
from simulation.scene import Scene

AIR = decimal("1.2", DENSITY)
STILL_AIR_VISCOSITY = decimal("0.0000181", VISCOSITY)
DIAMETER = decimal("0.127", METRE)
AREA = 0.25 * math.pi * DIAMETER * DIAMETER


def _ball(c_d="0.47"):
    return air_drag.AirDrag(decimal(c_d, DIMENSIONLESS), AREA, DIAMETER, AIR, STILL_AIR_VISCOSITY)


def test_the_drag_is_a_scalar_times_the_velocity_against_it_growing_as_its_square():
    drag = _ball()
    v = Vector2(decimal("3", METRE_PER_SECOND), decimal("-4", METRE_PER_SECOND))
    force = drag.force(v)
    kappa = 0.5 * AIR * decimal("0.47", DIMENSIONLESS) * AREA
    assert force.dimension == NEWTON
    assert force.dot(v).upper < 0.0  # against the motion
    assert abs(force.magnitude() - kappa * decimal("25", METRE_PER_SECOND**2)).upper < 1e-12
    doubled = drag.force(v * 2.0)
    assert abs(doubled.magnitude() - 4.0 * force.magnitude()).upper < 1e-12


def test_the_reynolds_number_says_whether_a_sphere_is_in_the_constant_drag_regime():
    drag = _ball()
    assert drag.inside(decimal("10", METRE_PER_SECOND))  # Re = 8.4e4
    assert not drag.inside(decimal("0.05", METRE_PER_SECOND))  # Re = 421
    assert not drag.inside(decimal("40", METRE_PER_SECOND))  # Re = 3.4e5, the drag crisis


def test_a_globe_dropped_in_still_air_reaches_root_two_m_g_over_rho_c_d_a():
    mass = decimal("0.0313", KILOGRAM)
    scene = Scene()
    scene.set_axes(2)
    scene.set_planet("earth")
    scene.set_step_size(decimal("0.002", SECOND))
    globe = scene.add_body("Globe", Vector2(0.0 * METRE, decimal("67", METRE)),
                           Vector2(0.0 * METRE_PER_SECOND, 0.0 * METRE_PER_SECOND), mass)  # fmt: skip
    scene.set_air_drag(globe.id, decimal("0.47", DIMENSIONLESS), AREA, DIAMETER, AIR,
                       STILL_AIR_VISCOSITY)  # fmt: skip
    scene.stop_at_time(decimal("6", SECOND))
    scene.run()
    reading = scene.air_drag_reading(globe.id)
    terminal = reading["terminal speed"]
    assert 9.2 < terminal.value < 9.4  # sqrt(2 m g / (rho C_d A)), g = 9.80 m/s^2
    closed = reading["closed form speed"]  # v_t tanh(g t / v_t), its range declared
    speed = globe.particle.v.magnitude()
    assert abs(speed - closed).upper < closed.value * 1e-4
    assert abs(speed - terminal).upper < 0.01 * terminal.value  # within 1% after 6 s
    assert globe.particle.v[1].value < 0.0


def test_a_drop_from_rest_is_flagged_below_re_ten_cubed_and_keeps_running():
    scene = Scene()
    scene.set_axes(2)
    scene.set_planet("earth")
    scene.set_step_size(decimal("0.002", SECOND))
    globe = scene.add_body("Globe", Vector2(0.0 * METRE, decimal("67", METRE)),
                           Vector2(0.0 * METRE_PER_SECOND, 0.0 * METRE_PER_SECOND),
                           decimal("0.0313", KILOGRAM))  # fmt: skip
    scene.set_air_drag(globe.id, decimal("0.47", DIMENSIONLESS), AREA, DIAMETER, AIR,
                       STILL_AIR_VISCOSITY)  # fmt: skip
    scene.stop_at_time(decimal("0.1", SECOND))
    scene.run()
    [span] = scene.air_drag_flags()[globe.id]
    assert span["start"].value == 0.0
    assert 0.010 < span["end"].value < 0.016  # Re = 10^3 at v = 0.119 m/s, t = v / g
    assert "A9.27" in span["reason"]
    assert scene.time.value > 0.099  # the run went on


def test_without_drag_the_terminal_speed_is_none_and_the_fall_is_free():
    drag = _ball("0")
    assert (
        drag.terminal_speed(decimal("0.0313", KILOGRAM) * decimal("9.8", NEWTON / KILOGRAM)) is None
    )


def test_the_quadratic_drag_law_is_registered_cited_and_tested():
    [law] = [a for a in ASSUMPTIONS if a.id == "A9.27"]
    assert uncited_enforcers([law]) == [] and missing_tests([law]) == []
    assert numbered([a.id for a in ASSUMPTIONS], 9)
