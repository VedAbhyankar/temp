"""Tier 10 - H kept in a band by a step that keeps phase-space area.

The spec's third scenario. A 1 m pendulum released at 60 degrees in the Earth's pull
has H_0 = -m g l cos 60 = -4.91011 J for 1 kg, its energy zero at the pivot, on the
ground. Stepped at 0.05 s (omega h = 0.157):

- forward Euler, Tier 0's baseline, gives the bob the energy to go over the top within
  5 s: each step grows the area of phase space by 1 + omega^2 h^2;
- classical RK4 loses H steadily, 1.43 x 10^-4 of it each 50 s: its error has no bound
  in time, 1.4% in the 5000 s of the preset HAMILTONIAN_KEPT;
- Stormer-Verlet keeps H within 0.6% of H_0, and the band it keeps after 1000 s is the
  band it kept at the start: the step is a symplectic map, the exact flow of a nearby
  Hamiltonian, and H only oscillates about that one's level.

Each Verlet step's Jacobian, taken in the proven arithmetic by one dual seed per
component of (q, p), satisfies Phi^T Omega Phi = Omega within its ranges; RK4's and
Euler's surely do not.
"""

import math

from engine.tier0_kinematics_scalar.quantity import SECOND, Quantity, decimal
from engine.tier3_energy.units import JOULE
from engine.tier10_analytical import integrators
from engine.tier10_analytical.coordinates import PhaseState, State
from engine.tier10_analytical.hamiltonian import HamiltonianSystem

from test_tier10_pendulum import pendulum

H0 = -0.5 * 3.986004418e14 / 6371008.8**2  # J, -m g l cos 60 for 1 kg on 1 m


def start(system):
    return system.to_phase(State([math.radians(60.0)], [0.0], 0.0))


def test_the_hamiltonian_is_the_legendre_transform_and_t_plus_u_on_fixed_places():
    system = pendulum()
    h = HamiltonianSystem.from_lagrangian(system)
    phase = system.to_phase(State([0.4], [1.3], 0.0))
    state = h.inverse_legendre(phase)
    assert abs(state.q_dot[0] - 1.3) < 1e-15  # q_dot = M^-1 p, back again
    t_plus_u = system.kinetic_energy([0.4], [1.3], 0.0) + system.potential_energy([0.4], 0.0)
    assert abs(h.hamiltonian(phase) - t_plus_u) < 1e-14
    assert abs(h.hamiltonian(start(system)) - H0) < 1e-5  # the planet's pull, 10^-6 off a uniform g
    assert h.is_separable([0.4], 0.0)


def test_stormer_verlet_keeps_h_in_a_band_that_does_not_grow_where_rk4_drifts_and_euler_flies():
    system = pendulum()
    dt = 0.05
    mass = integrators.separable_mass(system, [0.0], 0.0)
    phase, worst_early, worst_late = start(system), 0.0, 0.0
    begin = system.hamiltonian(phase.q, phase.p, 0.0)
    for k in range(20000):
        phase = integrators.stormer_verlet(system, phase, dt, mass)
        if k % 7 == 0:
            gap = abs(system.hamiltonian(phase.q, phase.p, phase.t) - begin)
            if k < 2000:
                worst_early = max(worst_early, gap)
            elif k >= 18000:
                worst_late = max(worst_late, gap)
    assert worst_late < 6e-3 * abs(begin) and worst_late < 1.05 * worst_early
    state, losses = State([math.radians(60.0)], [0.0], 0.0), []
    for k in range(1, 10001):
        state = integrators.rk4(system, state, dt)
        if k % 1000 == 0:
            losses.append(system.energy_function(state.q, state.q_dot, state.t) - begin)
    assert losses[-1] < -1.3e-3 * abs(begin) and losses[-1] < 9.0 * losses[0]  # in step with t
    state = State([math.radians(60.0)], [0.0], 0.0)
    for _ in range(100):
        state = integrators.forward_euler(system, state, dt)
    top = -2.0 * H0  # +m g l, the energy at the top
    assert system.energy_function(state.q, state.q_dot, state.t) > top  # over the top in 5 s


def test_each_verlet_step_is_symplectic_within_its_ranges_and_rk4s_and_eulers_are_not():
    system = pendulum()
    dt = decimal("0.05", SECOND)
    momentum = JOULE * SECOND
    phase = PhaseState([Quantity(0.7)], [Quantity(-1.9, momentum)], 0.0 * SECOND)
    mass = integrators.separable_mass(system, phase.q, phase.t)
    for method, keeps in (("stormer-verlet", True), ("rk4", False), ("forward-euler", False)):
        step = integrators.phase_step(system, method, dt, mass)
        jacobian = integrators.step_jacobian(step, phase)
        assert integrators.is_symplectic(integrators.symplectic_defect(jacobian)) == keeps
    euler = integrators.step_jacobian(integrators.phase_step(system, "forward-euler", dt), phase)
    assert integrators.area_ratio(euler).value > 1.0  # 1 + omega^2 h^2 cos(theta) here
