"""Tier 10 - the implicit midpoint rule, each step proven by Krawczyk's test.

The double pendulum's mass matrix depends on its angles, M_12 = m l^2 cos(theta_1 -
theta_2), so its H is not separable and Stormer-Verlet refuses it (A10.9). The implicit
midpoint rule, z1 = z0 + h X((z0 + z1) / 2), is symplectic for any H. Released at 120
degrees and 120 degrees, a chaotic start, and stepped for 20 s, it keeps H in a band of
order h^2: halving the step from 10 ms to 5 ms narrows the band by 3 to 5, and the band
is a few parts in 10^3 of the 44.19 J the pendulum holds above its rest. RK4 at 10 ms
holds H closer over 20 s, being of order 4, but its loss grows with the time: the last
4 s lose over 100 times what the first 4 s lose.

One step, solved in floats by Newton's method, is proven by Krawczyk's test with
epsilon-inflation: exactly one solution of the step's equation lies in a box about the
float one, a box as wide as the uncertainty of the Earth's GM and radius makes it, and
the step's Jacobian there, the Cayley transform, keeps Phi^T Omega Phi = Omega within
its ranges.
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


def worst_gaps(system, step, dt, seconds=20.0, parts=5):
    """The largest |H - H(0)| in each of `parts` equal spans of the run."""
    phase = released(system)
    begin = system.hamiltonian(phase.q, phase.p, 0.0)
    n = round(seconds / dt)
    worst = [0.0] * parts
    for k in range(n):
        phase = step(system, phase, dt)
        gap = abs(system.hamiltonian(phase.q, phase.p, phase.t) - begin)
        worst[k * parts // n] = max(worst[k * parts // n], gap)
    return worst


def rk4_in_phase(system, phase, dt):
    state = integrators.rk4(system, system.to_state(phase), dt)
    return system.to_phase(state)


def test_the_implicit_midpoint_rule_keeps_the_double_pendulums_h_in_a_band_of_order_h2():
    system = double_pendulum()
    above_rest = system.hamiltonian(released(system).q, [0.0, 0.0], 0.0) - system.hamiltonian(
        [0.0, 0.0], [0.0, 0.0], 0.0
    )
    assert abs(above_rest - 44.191) < 1e-3  # m g l (3 - 3 cos 120 degrees) = 4.5 m g l
    coarse = max(worst_gaps(system, integrators.implicit_midpoint, 0.01))
    fine = max(worst_gaps(system, integrators.implicit_midpoint, 0.005))
    assert coarse < 5e-3 * above_rest and 3.0 < coarse / fine < 5.0
    lost = worst_gaps(system, rk4_in_phase, 0.01)
    assert lost[-1] > 100.0 * lost[0]  # RK4's loss grows with the time


def test_one_implicit_step_is_proven_by_krawczyks_test_and_its_jacobian_is_symplectic():
    system, dt = double_pendulum(), 0.01
    start = released(system)
    end = integrators.implicit_midpoint(system, start, dt)
    proven = krawczyk.prove_midpoint_step(system, start, end, dt)
    assert proven is not None
    for x, box in zip(end.flat(), proven.flat()):
        assert box.lower <= x <= box.upper and box.radius < 1e-8 * max(abs(x), 1.0)
    phi = krawczyk.midpoint_jacobian(system, start, proven, dt)
    assert integrators.is_symplectic(integrators.symplectic_defect(phi))
    assert abs(proven.t.value - 0.01) < 1e-17 and proven.t.dimension == SECOND
    shifted = type(end)([end.q[0] + 1e-6, end.q[1]], end.p, end.t)
    found = krawczyk.prove_midpoint_step(system, start, shifted, dt)  # the box widens to it
    assert found.q[0].lower <= end.q[0] <= found.q[0].upper < shifted.q[0]
    log = []
    _, again = krawczyk.proven_midpoint(system, start, dt, log)
    assert log == [] and again.q[0].lower <= end.q[0] <= again.q[0].upper
    assert isinstance(proven.q[0], Quantity)


def test_krawczyks_first_box_fails_about_a_wrong_guess_and_a_failing_step_is_halved():
    system, dt = double_pendulum(), 0.01
    start = released(system)
    end = integrators.implicit_midpoint(system, start, dt)
    centre = [end.q[0] + 1e-6] + list(end.flat())[1:]
    one_box = krawczyk.inflated_krawczyk(
        *krawczyk.midpoint_equation(system, start, dt), centre, [1e-9] * 4, tries=1
    )
    assert one_box is None
    log = []
    halved, _ = krawczyk.proven_midpoint(system, start, 0.6, log)  # Newton fails at 0.6 s
    assert log[0] == (0.0, 0.6) and {dt for _, dt in log} <= {0.6, 0.3, 0.15}
    assert abs(halved.t - 0.6) < 1e-15
    with pytest.raises(integrators.UnsolvedStepError, match="A10.8"):
        krawczyk.proven_midpoint(system, start, 0.6, halvings=0)
