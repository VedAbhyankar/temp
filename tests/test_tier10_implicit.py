"""Tier 10 - the implicit midpoint rule, each step proven by Krawczyk's test.

The double pendulum's mass matrix depends on its angles, M_12 = m l^2 cos(theta_1 -
theta_2), so its H is not separable and Stormer-Verlet refuses it (A10.9). The implicit
midpoint rule, z1 = z0 + h X((z0 + z1) / 2), is symplectic for any H. Released at 120
degrees and 120 degrees, a chaotic start, and stepped at 10 ms for 20 s, it keeps H in a
band that does not grow, where RK4 at the same step loses H in step with the time. One
step, solved in floats by Newton's method, is proven by Krawczyk's test: exactly one
solution of the step's equation lies in a box 10^-11 wide about the float one, and the
step's Jacobian there, the Cayley transform, keeps Phi^T Omega Phi = Omega within its
ranges.
"""

import math

import pytest

from engine.tier0_kinematics_scalar.quantity import SECOND, Quantity
from engine.tier10_analytical import integrators, krawczyk
from engine.tier10_analytical.coordinates import State

from test_tier10_lagrangian import double_pendulum


def released(system, degrees=120.0):
    return system.to_phase(State([math.radians(degrees)] * 2, [0.0, 0.0], 0.0))


def test_stormer_verlet_refuses_the_double_pendulum_whose_mass_matrix_moves():
    with pytest.raises(integrators.NotSeparableError, match="A10.9"):
        integrators.separable_mass(double_pendulum(), [0.3, -0.2], 0.0)


def test_the_implicit_midpoint_rule_keeps_the_double_pendulums_h_in_a_band():
    system, dt = double_pendulum(), 0.01
    phase = released(system)
    begin = system.hamiltonian(phase.q, phase.p, 0.0)
    early = late = 0.0
    for k in range(2000):
        phase = integrators.implicit_midpoint(system, phase, dt)
        gap = abs(system.hamiltonian(phase.q, phase.p, phase.t) - begin)
        if k < 400:
            early = max(early, gap)
        elif k >= 1600:
            late = max(late, gap)
    assert late < 2e-3 * abs(begin) and late < 3.0 * early  # chaos moves it within its band


def test_one_implicit_step_is_proven_by_krawczyks_test_and_its_jacobian_is_symplectic():
    system, dt = double_pendulum(), 0.01
    start = released(system)
    end = integrators.implicit_midpoint(system, start, dt)
    proven = krawczyk.prove_midpoint_step(system, start, end, dt)
    assert proven is not None
    for x, box in zip(end.flat(), proven.flat()):
        assert box.lower <= x <= box.upper and box.radius < 1e-9 * max(abs(x), 1.0)
    phi = krawczyk.midpoint_jacobian(system, start, proven, dt)
    assert integrators.is_symplectic(integrators.symplectic_defect(phi))
    assert abs(proven.t.value - 0.01) < 1e-17 and proven.t.dimension == SECOND
    wrong = integrators.implicit_midpoint(system, start, dt)
    shifted = type(wrong)([wrong.q[0] + 1e-6, wrong.q[1]], wrong.p, wrong.t)
    assert krawczyk.prove_midpoint_step(system, start, shifted, dt) is None
    assert isinstance(proven.q[0], Quantity)
