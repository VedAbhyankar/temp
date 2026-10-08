"""Tier 10 re-opened for B7 - three catalogue kinds, each checked by its own number.

- Henon and Heiles's body: U = 1/2 (x^2 + y^2) + x^2 y - y^3 / 3 at 1 kg, 1/s and 1 m,
  whose accelerations are -(x + 2 x y) and -(y + x^2 - y^2).
- A pendulum 0.2 m long whose pivot is shaken 2 cm up and down: at 150 rad/s, above
  Kapitza's averaged threshold sqrt(2 g l) / a = 99.097 rad/s, it stands upside down; at
  80 rad/s it falls.
- Two lumps on a rod about a planet, the planar spin-orbit model: theta_ddot =
  -(omega_0^2 / 2) (G M / r^3) sin 2 (theta - phi) for a short rod, and omega_0 above
  sqrt(3), more than two lumps can give, is refused (A10.22).
"""

import math

import pytest

from engine.tier0_kinematics_scalar.quantity import DIMENSIONLESS, SECOND, decimal
from engine.tier10_analytical import catalog, integrators
from engine.tier10_analytical.coordinates import State


def test_henon_and_heiles_body_is_pulled_by_the_slope_of_their_potential():
    body = catalog.build("henon heiles")
    x, y = 0.1, 0.2
    ax, ay = body.accelerations([x, y], [0.3, -0.1], 0.0)
    assert abs(ax + (x + 2 * x * y)) < 1e-14
    assert abs(ay + (y + x * x - y * y)) < 1e-14
    assert abs(body.potential_energy([x, y], 0.0) - (0.5 * (x * x + y * y) + x * x * y
                                                     - y**3 / 3)) < 1e-15  # fmt: skip


def _upright_after(spin, seconds=2.0, dt=2e-4):
    """The largest tilt from the top over `seconds`, a release 0.1 rad from it."""
    system = catalog.build("shaken pendulum", spin=decimal(spin, DIMENSIONLESS / SECOND))
    state, worst = State([math.pi - 0.1], [0.0], 0.0), 0.0
    for _ in range(round(seconds / dt)):
        state = integrators.rk4(system, state, dt)
        worst = max(worst, abs(state.q[0] - math.pi))
    return worst


def test_a_pendulum_whose_pivot_is_shaken_fast_enough_stands_on_its_head():
    assert _upright_after("150") < 0.15
    assert _upright_after("80") > 1.0


def test_two_lumps_feel_the_gravity_gradient_torque_of_the_spin_orbit_model():
    body = catalog.build("spin orbit")
    gm, r = body.parameters["planet_gm"].value, 1.4815e9
    rate = math.sqrt(gm / r**3)
    angle = math.radians(30.0)
    _, _, spin = body.accelerations([r, 0.0, angle], [0.0, rate, rate], 0.0)
    expected = -(0.89**2 / 2.0) * gm / r**3 * math.sin(2.0 * angle)
    assert abs(spin / expected - 1.0) < 1e-6


def test_an_asphericity_beyond_what_two_lumps_can_give_is_refused():
    with pytest.raises(ValueError, match="A10.22"):
        catalog.build("spin orbit", omega0=decimal("1.8", DIMENSIONLESS))
