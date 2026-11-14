"""Tier 10 - a proven band for H under Stormer-Verlet in a linear system.

A 1 kg mass on a spring of 9.86960 N/m (omega = pi rad/s), released 0.1 m out and
stepped by Verlet at 0.05 s (omega h = 0.157) for 10^4 steps. The step keeps
H~ = p^2 / (2m) + 1/2 k (1 - (omega h / 2)^2) q^2 to rounding, 10^-14 of itself, and H
stays between H~ and H~ (1 + (omega h)^2 / (4 - (omega h)^2)): above H~ by at most
0.621%, at every one of the 10^4 steps. Worked in the proven arithmetic, H~ after a
step agrees with H~ before it within the step's own rounding.
"""

import math

from engine.tier0_kinematics_scalar.quantity import (
    METRE,
    SECOND,
    Quantity,
    agrees,
    decimal,
)
from engine.tier2_dynamics.units import KILOGRAM, NEWTON
from engine.tier3_energy.units import JOULE
from engine.tier10_analytical import bands, integrators
from engine.tier10_analytical.coordinates import Coordinates, PhaseState
from engine.tier10_analytical.lagrangian import LagrangianSystem
from engine.tier10_analytical.numbers import vector

STIFFNESS = math.pi**2  # N/m, omega = pi rad/s for 1 kg


def oscillator():
    return LagrangianSystem(
        Coordinates(("x", METRE)),
        {"mass": decimal("1", KILOGRAM), "k": Quantity(STIFFNESS, NEWTON / METRE)},
        lambda q, t, p: 0.5 * p.k * q[0] * q[0],
        places=lambda q, t, p: [vector(q[0])],
        masses=("mass",),
    )


def test_verlet_keeps_the_shadow_energy_and_h_stays_in_its_proven_band():
    system, dt = oscillator(), 0.05
    mass = integrators.separable_mass(system, [0.0], 0.0)
    phase = PhaseState([0.1], [0.0], 0.0)
    kept = bands.shadow_energy(0.1, 0.0, 1.0, STIFFNESS, dt)
    width = bands.band(math.pi, dt)
    assert abs(width - 0.0062068) < 1e-7
    for _ in range(10000):
        phase = integrators.stormer_verlet(system, phase, dt, mass)
        q, p = phase.q[0], phase.p[0]
        shadow = bands.shadow_energy(q, p, 1.0, STIFFNESS, dt)
        assert abs(shadow - kept) < 1e-14 * kept
        h = system.hamiltonian(phase.q, phase.p, phase.t)
        assert -1e-15 <= h - shadow <= width * shadow * (1.0 + 1e-12)


def test_in_the_proven_arithmetic_one_step_keeps_the_shadow_energy_within_its_rounding():
    system = oscillator()
    dt = decimal("0.05", SECOND)
    phase = PhaseState([Quantity(0.0731, METRE)], [Quantity(-0.21, JOULE * SECOND / METRE)],
                       0.0 * SECOND)  # fmt: skip
    mass = integrators.separable_mass(system, phase.q, phase.t)
    moved = integrators.stormer_verlet(system, phase, dt, mass)
    m, k = decimal("1", KILOGRAM), Quantity(STIFFNESS, NEWTON / METRE)
    before = bands.shadow_energy(phase.q[0], phase.p[0], m, k, dt)
    after = bands.shadow_energy(moved.q[0], moved.p[0], m, k, dt)
    assert agrees(before, after) and after.radius < 1e-15
