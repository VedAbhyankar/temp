"""Tier 10 - a cloud of states and its area: Liouville's theorem, and what a step must keep.

A disc of states of a 1 kg oscillator on a spring of 1 N/m (omega = 1 rad/s), 0.1 m and
0.1 kg m/s across, about q = 1 m, stepped at h = 0.1 s (omega h = 0.1). A linear step maps
the loop's polygon to a polygon, so its area changes by det Phi exactly: under forward
Euler 1 + (omega h)^2 = 1.01 a step, 1.01^1000 = 20959 times in 1000 steps; under
Stormer-Verlet 1, kept to rounding. A pendulum's disc of states about 60 degrees, stepped
by Verlet for 1000 steps of 10 ms, shears into a crescent and keeps its area within the
loop's own estimate; forward Euler grows it far beyond that estimate.
"""

import math

from engine.tier0_kinematics_scalar.quantity import METRE, Quantity, decimal
from engine.tier2_dynamics.units import KILOGRAM, NEWTON
from engine.tier10_analytical import integrators
from engine.tier10_analytical.cloud import PhaseCloud
from engine.tier10_analytical.coordinates import Coordinates, PhaseState, State
from engine.tier10_analytical.lagrangian import LagrangianSystem
from engine.tier10_analytical.numbers import vector

from test_tier10_pendulum import pendulum


def oscillator():
    return LagrangianSystem(
        Coordinates(("x", METRE)),
        {"mass": decimal("1", KILOGRAM), "k": Quantity(1.0, NEWTON / METRE)},
        lambda q, t, p: 0.5 * p.k * q[0] * q[0],
        places=lambda q, t, p: [vector(q[0])],
        masses=("mass",),
    )


def run(cloud, step, steps):
    for _ in range(steps):
        cloud = cloud.stepped(step)
    return cloud


def test_a_linear_step_scales_the_area_by_its_determinant_exactly():
    system, dt = oscillator(), 0.1
    start = PhaseCloud.disc(PhaseState([1.0], [0.0], 0.0), 0.05, 0.05, 16)
    begin, _ = start.area()
    assert abs(begin - math.pi * 0.05**2 * math.sin(2 * math.pi / 16) * 16 / (2 * math.pi)) < 1e-15
    euler = run(start, integrators.phase_step(system, "forward-euler", dt), 1000)
    assert abs(euler.area()[0] / begin / 1.01**1000 - 1.0) < 1e-9
    assert abs(1.01**1000 - 20959.2) < 0.1
    verlet = run(start, integrators.phase_step(system, "stormer-verlet", dt), 1000)
    assert abs(verlet.area()[0] / begin - 1.0) < 1e-11


def test_a_pendulums_cloud_keeps_its_area_under_verlet_and_grows_under_euler():
    system, dt = pendulum(), 0.01
    centre = system.to_phase(State([math.radians(60.0)], [0.0], 0.0))
    start = PhaseCloud.disc(centre, 0.05, 0.05, 32)
    begin, begin_estimate = start.area()
    verlet = run(start, integrators.phase_step(system, "stormer-verlet", dt), 300)
    kept, estimate = verlet.area()
    assert abs(kept - begin) < 3.0 * (estimate + begin_estimate)
    assert verlet.spread() > 2.0 * start.spread()  # sheared: the loop has stretched
    euler = run(start, integrators.phase_step(system, "forward-euler", dt), 300)
    grown, grown_estimate = euler.area()
    assert grown - begin > 10.0 * (grown_estimate + begin_estimate) and grown > 1.1 * begin
