"""Tier 10 - the catalogue of systems, each entry built and checked by its own number.

- A bead on a hoop of 0.5 m rests at the bottom while the hoop turns slower than
  sqrt(g / R) = 4.43175 rad/s; faster, the bottom is unstable, and at 6 rad/s the bead
  rests at 56.937 degrees, where cos theta = g / (R Omega^2), and swings about it at
  5.0284 rad/s = Omega sin theta.
- A bead on a cycloid of rolling radius 0.5 m reaches the bottom 0.70888 s after its
  release, pi sqrt(R / g), from any height: the tautochrone.
- A bead on a straight wire 1 m down and pi/2 m along reaches the bottom at 0.84034 s.
- A spring pendulum hanging 1 m at rest bounces at 6.26745 rad/s and swings at 3.13372.
- The catalogue refuses a kind it does not hold and a parameter its entry does not take.
"""

import math

import pytest

from engine.tier0_kinematics_scalar.quantity import DIMENSIONLESS, SECOND, decimal
from engine.tier10_analytical import catalog, integrators, modes
from engine.tier10_analytical.coordinates import State

G = 3.986004418e14 / 6371008.8**2  # the Earth's pull at its mean radius, 9.82022 m/s^2


def until(system, state, dt, crossed):
    """Step by RK4 until crossed(last, now); the time there by linear interpolation."""
    last = state
    while True:
        now = integrators.rk4(system, last, dt)
        share = crossed(last, now)
        if share is not None:
            return last.t + share * dt
        last = now


def test_the_bead_climbs_the_hoop_once_it_turns_faster_than_4_43175_rad_per_s():
    assert abs(math.sqrt(G / 0.5) - 4.43175) < 5e-6
    slow = catalog.bead_on_hoop(spin=decimal("4", DIMENSIONLESS / SECOND))
    [bottom] = modes.normal_modes(slow, [0.0])
    assert bottom.stable
    fast = catalog.bead_on_hoop()  # 6 rad/s
    [tipped] = modes.normal_modes(fast, [0.0])
    assert not tipped.stable
    [angle] = modes.equilibrium(fast, [1.0])
    assert abs(math.degrees(angle.value) - 56.937) < 5e-4
    assert abs(math.cos(angle.value) - G / (0.5 * 36.0)) < 1e-6
    [about] = modes.normal_modes(fast, [angle])
    assert abs(about.frequency.value - 5.0284) < 5e-5
    assert abs(about.frequency.value - 6.0 * math.sin(angle.value)) < 1e-6


def test_beads_on_one_cycloid_reach_the_bottom_together_from_any_height():
    system = catalog.bead_on_cycloid()
    expected = math.pi * math.sqrt(0.5 / G)
    assert abs(expected - 0.70888) < 5e-6
    for start in (0.5, 1.5, 3.0):  # theta; the cusp is at pi

        def reached(a, b):
            return -a.q[0] / (b.q[0] - a.q[0]) if a.q[0] > 0.0 >= b.q[0] else None

        arrival = until(system, State([start], [0.0], 0.0), 1e-4, reached)
        assert abs(arrival - expected) < 1e-5


def test_the_straight_wire_is_shorter_and_slower():
    system = catalog.bead_on_line()
    length = math.hypot(1.0, math.pi / 2.0)

    def reached(a, b):
        return (length - a.q[0]) / (b.q[0] - a.q[0]) if a.q[0] < length <= b.q[0] else None

    arrival = until(system, State([0.0], [0.0], 0.0), 1e-4, reached)
    assert abs(arrival - 0.84034) < 2e-5
    assert abs(arrival - length * math.sqrt(2.0 / G)) < 1e-5


def test_the_spring_pendulum_bounces_at_twice_its_swing():
    system = catalog.spring_pendulum()
    rest = modes.equilibrium(system, [0.99, 0.0])
    assert abs(rest[0].value - 1.0) < 1e-5
    swing, bounce = modes.normal_modes(system, rest)
    assert abs(swing.frequency.value - 3.13372) < 1e-4
    assert abs(bounce.frequency.value - 6.26745) < 2e-4
    assert abs(bounce.frequency.value / swing.frequency.value - 2.0) < 1e-4


def test_the_catalogue_refuses_what_it_does_not_hold():
    with pytest.raises(KeyError, match="catalogue"):
        catalog.build("a teapot")
    with pytest.raises(ValueError, match="unknown parameters"):
        catalog.build("pendulum", spin=decimal("1", DIMENSIONLESS))
    for kind in catalog.KINDS:
        system = catalog.build(kind)
        n = len(system.coordinates)
        q = [1.0] + [0.1] * (n - 1) if kind in ("spring pendulum", "central power") else [0.3] * n
        assert len(system.accelerations(q, [0.0] * n, 0.0)) == n
