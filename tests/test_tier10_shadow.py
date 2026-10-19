"""Tier 10 - Stormer-Verlet's modified Hamiltonian on a nonlinear system.

A 1 m pendulum of 1 kg let go at 60 degrees, stepped by Verlet for 20 s at 0.05 s and at
0.025 s. H departs from its start by a share of order h^2 (0.56 % and 0.14 %), and
H + h^2 H2, H2 = (1/12) V''(v, v) - (1/24) F . M^-1 F, by a share of order h^4 (2.4e-5 and
1.5e-6): halving the step divides the first by about 4 and the second by about 16 (A10.10).
A system whose mass matrix moves with its coordinates is refused the shadow, as it is the step
(A10.9).
"""

import math

import pytest

from engine.tier10_analytical import bands, catalog, integrators
from engine.tier10_analytical.coordinates import PhaseState


def _worst(dt, span=20.0):
    system = catalog.build("pendulum")
    phase = PhaseState([math.radians(60.0)], [0.0], 0.0)
    mass = integrators.separable_mass(system, list(phase.q), 0.0)
    h0 = system.hamiltonian(list(phase.q), list(phase.p), 0.0)
    s0, _ = bands.verlet_shadow(system, phase, dt, mass)
    worst_h = worst_s = 0.0
    for _ in range(round(span / dt)):
        phase = integrators.stormer_verlet(system, phase, dt, mass)
        shadow, correction = bands.verlet_shadow(system, phase, dt, mass)
        worst_h = max(worst_h, abs(shadow - correction - h0))
        worst_s = max(worst_s, abs(shadow - s0))
    return worst_h / abs(h0), worst_s / abs(h0)


def test_verlet_keeps_its_modified_hamiltonian_to_order_h4_on_a_pendulum():
    coarse, fine = _worst(0.05), _worst(0.025)
    assert 3.5 < coarse[0] / fine[0] < 4.5  # H: of order h^2
    assert 13.0 < coarse[1] / fine[1] < 19.0  # H + h^2 H2: of order h^4
    assert coarse[1] < coarse[0] / 100.0


def test_the_shadow_is_refused_where_verlet_is():
    system = catalog.build("double pendulum")
    phase = PhaseState([0.3, -0.2], [0.0, 0.0], 0.0)  # sin(q1 - q2) != 0: M moves
    with pytest.raises(integrators.NotSeparableError, match="A10.9"):
        bands.verlet_shadow(system, phase, 0.01)
