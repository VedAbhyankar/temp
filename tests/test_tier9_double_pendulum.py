"""Tier 9's trigger to leave: a double pendulum built from Tier 8's joints.

Two 1 kg disc bobs hang in the Earth's pull on distance joints of 1 m, the pivot to
the first and the first to the second. They are released at rest in the slow normal
mode, theta_1 = 2 degrees and theta_2 = sqrt(2) x 2 degrees, the shape in which both
links swing in step at one frequency, sqrt((2 - sqrt 2) g / L) = 2.39845 rad/s for
g = 9.82022 m/s^2 and L = 1 m.

The test asks three things over 20 s:

- the mechanical energy kept within 10^-9 of the energy above the resting state,
  0.023928 J, read as a fraction of it;
- each joint's length kept within 10^-9 m;
- the first bob's angular frequency, from its crossings of the vertical, agreeing with
  the slow mode's within 2 x 10^-4 of it. An exact solution at 2 degrees swings at
  2.39820 rad/s, 1.04 x 10^-4 below the linear figure (docs/project/plans/archive/tier10.md, Q3), and
  the tolerance holds that amplitude correction (Tier 9's A9.23).

Tier 8's joints keep each length on the velocities and move the bodies back by
projection, declaring the distance moved and the energy each correction changes
(Tier 8's A8.7): the run drifts at its joints, and its energy moves with each
correction. Deriving the double pendulum's equations force by force needs both rods'
tensions as unknowns, and a third link triples the work: the spec's reason for
Tier 10, where one function, L = T - U, gives the equations of any such system.

The test is written in Tier 9's vocabulary, the names of Tier 8's and Tier 9's plans
(docs/project/plans/archive/tier8.md, `add_distance_joint`), and is a strict expected failure: while
Tier 8's joints are not on main the scene has no `add_distance_joint` and the test
raises AttributeError; once they are, the joints leak and the assertions fail. The
drift measured then is logged in Tier 9's notes. Tier 10's own test of the same scene,
tests/test_tier10_lagrangian.py, passes.
"""

import math

import pytest

from mathematics.core.quantity import METRE, METRE_PER_SECOND, SECOND, decimal
from mathematics.geometry.vector import Vector2
from mathematics.core.units_dynamics import KILOGRAM
from physics.rotation import shapes
from simulation.observables import readings
from simulation.scene import Scene

LINK = 1.0  # m, each joint's length
SLOW_MODE = math.sqrt((2.0 - math.sqrt(2.0)) * 9.82022 / LINK)  # rad/s, 2.39845
ABOVE_REST = 0.023928  # J, the energy above the resting state at the release


def hanging(angle, from_place):
    """The place at the end of a 1 m link hanging from `from_place` at `angle` from the
    vertical."""
    return from_place + LINK * Vector2(math.sin(angle) * METRE, -math.cos(angle) * METRE)


@pytest.mark.xfail(
    strict=True,
    raises=(AttributeError, AssertionError),
    reason="Tier 8's joints keep their lengths by projection: the double pendulum drifts at its "
    "joints and its energy moves with each correction",
)
def test_a_double_pendulum_built_from_joints_keeps_its_energy_and_its_slow_mode():
    scene = Scene(step_size=decimal("0.001", SECOND), axes=2)
    scene.set_planet("earth")
    scene.set_integrator("velocity verlet")
    first_angle = math.radians(2.0)
    second_angle = math.sqrt(2.0) * first_angle
    rest = Vector2(0.0 * METRE_PER_SECOND, 0.0 * METRE_PER_SECOND)
    pivot = Vector2(0.0 * METRE, 0.0 * METRE)
    first_place = hanging(first_angle, pivot)
    second_place = hanging(second_angle, first_place)
    disc = shapes.Disc(decimal("0.05", METRE))
    first = scene.add_rigid_body("First bob", first_place, rest, decimal("1", KILOGRAM), disc)
    second = scene.add_rigid_body("Second bob", second_place, rest, decimal("1", KILOGRAM), disc)
    scene.add_distance_joint("Upper link", first.id, first_place, anchor_second=pivot)
    scene.add_distance_joint("Lower link", second.id, second_place, first.id, first_place)
    start = readings.system(scene)["mechanical_nominal"]["value"]
    crossings, last = [], first_place[0].value
    while scene.time.value < 20.0 - 1e-9:
        scene.step()
        x1, x2 = first.particle.x, second.particle.x
        assert abs((x1 - pivot).magnitude().value - LINK) < 1e-9
        assert abs((x2 - x1).magnitude().value - LINK) < 1e-9
        energy = readings.system(scene)["mechanical_nominal"]["value"]
        assert abs(energy - start) < 1e-9 * ABOVE_REST
        if last > 0.0 >= x1[0].value:
            crossings.append(scene.time.value)
        last = x1[0].value
    periods = (crossings[-1] - crossings[0]) / (len(crossings) - 1)
    assert abs(2.0 * math.pi / periods - SLOW_MODE) < 2e-4 * SLOW_MODE
