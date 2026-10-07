"""Tier 10 - a Lagrangian typed as text (decision D16): T and U read by a parser of
arithmetic, sin, cos, sqrt, exp and log over the named coordinates, with no eval.

The spring pendulum typed by hand, T = 1/2 m (r_dot^2 + r^2 theta_dot^2) and U the spring's
energy plus the planet's pull at the bob, r - R written (|x|^2 + 2 R y)/(r + R) as the
catalogue writes it, gives the catalogue's accelerations: equal in floats to rounding, and
overlapping ranges in the proven arithmetic.
"""

import pytest

from engine.tier0_kinematics_scalar.quantity import DIMENSIONLESS, METRE, SECOND, Quantity
from engine.tier10_analytical import catalog
from engine.tier10_analytical.typed import TypedError, parse, typed_system
from simulation import readings
from simulation.scene import Scene

KINETIC = "0.5 * mass * (r_dot^2 + r^2 * theta_dot^2)"
RISE = "(r^2 - 2*radius*r*cos(theta))"
DISTANCE = f"sqrt({RISE} + radius^2)"
POTENTIAL = (
    f"0.5*stiffness*(r - natural)^2 + gm*mass*{RISE} / (radius*{DISTANCE}*({DISTANCE} + radius))"
)


def test_a_typed_spring_pendulum_gives_the_catalogues_accelerations_within_ranges():
    reference = catalog.spring_pendulum()
    typed = typed_system(reference.coordinates, reference.parameters, KINETIC, POTENTIAL)
    a, b = reference.accelerations([1.1, 0.4], [0.3, -0.7], 0.0), typed.accelerations(
        [1.1, 0.4], [0.3, -0.7], 0.0
    )
    assert all(abs(x - y) <= 1e-14 * max(abs(x), 1.0) for x, y in zip(a, b))
    q = [Quantity(1.1, METRE), Quantity(0.4, DIMENSIONLESS)]
    v = [Quantity(0.3, METRE / SECOND), Quantity(-0.7, DIMENSIONLESS / SECOND)]
    t = Quantity(0.0, SECOND)
    for x, y in zip(reference.accelerations(q, v, t), typed.accelerations(q, v, t)):
        assert x.lower <= y.upper and y.lower <= x.upper and x.radius < 1e-6


@pytest.mark.parametrize("text", ["__import__('os')", "r ** 2", "foo(r)", "r +", "r ^ 2.5"])
def test_text_outside_the_grammar_is_refused_with_its_place(text):
    with pytest.raises(TypedError):
        parse(text, ["r"])


def test_a_typed_potential_never_sees_a_velocity():
    """A10.15: U is of the coordinates at one moment and of t; a rate in U is refused."""
    reference = catalog.spring_pendulum()
    with pytest.raises(TypedError, match="r_dot"):
        typed_system(reference.coordinates, reference.parameters, KINETIC, "mass * r_dot")


def test_the_scene_runs_a_typed_system_beside_its_catalogue_twin():
    scene = Scene()
    reference = catalog.spring_pendulum()
    start = (
        [Quantity(1.1, METRE), Quantity(0.4)],
        [Quantity(0.0, METRE / SECOND), Quantity(0.0, DIMENSIONLESS / SECOND)],
    )
    scene.add_lagrangian_system("Catalogue", "spring pendulum", start)
    pairs = [("r", METRE), ("theta", DIMENSIONLESS)]
    scene.add_typed_system("Typed", pairs, reference.parameters, KINETIC, POTENTIAL, start)
    for name in ("Catalogue", "Typed"):
        scene.set_system_integrator(name, "rk4")
    for _ in range(100):
        scene.step()
    one, other = readings.lagrangian_systems(scene)
    for a, b in zip(one["coordinates"], other["coordinates"]):
        assert abs(a["q"] - b["q"]) < 1e-12
