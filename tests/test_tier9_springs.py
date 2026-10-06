"""Tier 9's springs, dashpots, drag and drives, and bodies stepped together on them.

Two bodies 1.2 m apart on a spring of rest length 1 m and 100 N/m pull each other with
20 N, equal and opposite along the line between them, and the spring stores 2 J. A spring
of zero rest length pulls with k times the separation, the same law in every direction. A
dashpot of 4 kg/s whose ends part at 0.5 m/s resists with 2 N. A damping below zero takes
energy from nowhere and is refused, unless the scene names the wind or the walkers that
feed it. A drive of 1 N at 10 rad/s reads cos(1000) N at t = 100 s.

Two 1 kg bodies joined by a spring in free space keep their momentum through a thousand
steps. Two that close at 1 m/s each on a spring of zero rest length stick where they meet,
and the kinetic energy their meeting loses, 1.5 J, is logged as heat.
"""

import math

import pytest

from engine.tier0_kinematics_scalar.quantity import (
    DIMENSIONLESS,
    METRE,
    METRE_PER_SECOND,
    SECOND,
    Quantity,
    agrees,
    decimal,
)
from engine.tier1_vectors.vector import Vector2
from engine.tier1_vectors.vector import agrees as vectors_agree
from engine.tier2_dynamics.units import KILOGRAM, NEWTON
from engine.tier3_energy.units import JOULE
from engine.tier4_momentum import momentum
from engine.tier9_oscillation.driving import DrivingForce
from engine.tier9_oscillation.spring import Dashpot, Spring, checked_damping
from engine.tier9_oscillation.stepping import SpringWorld
from engine.tier9_oscillation.system import SpringSystem
from engine.tier9_oscillation.units import DAMPING, PER_SECOND, STIFFNESS


def at(x, y):
    return Vector2(decimal(x, METRE), decimal(y, METRE))


def moving(x, y):
    return Vector2(decimal(x, METRE_PER_SECOND), decimal(y, METRE_PER_SECOND))


def test_a_stretched_spring_pulls_its_two_ends_together_equally_and_stores_half_k_s_squared():
    spring = Spring(decimal("100", STIFFNESS), decimal("1", METRE))
    pull = spring.pull(at("0", "0"), at("1.2", "0"))
    assert agrees(pull[0], decimal("20", NEWTON)) and pull[1].value == 0.0
    assert vectors_agree(spring.pull(at("1.2", "0"), at("0", "0")), -pull)
    assert agrees(spring.energy(decimal("1.2", METRE)), decimal("2", JOULE))
    plain = Spring(decimal("100", STIFFNESS), 0.0 * METRE)
    assert vectors_agree(plain.pull(at("0", "0"), at("0.3", "0.4")), Vector2(
        decimal("30", NEWTON), decimal("40", NEWTON)))  # fmt: skip
    with pytest.raises(ValueError, match="A9.1"):
        Spring(Quantity(-1.0, STIFFNESS), decimal("1", METRE))


def test_a_dashpot_resists_the_rate_its_ends_part_and_a_damping_below_zero_needs_a_source():
    dashpot = Dashpot(decimal("4", DAMPING))
    push = dashpot.pull(at("0", "0"), at("1", "0"), moving("0", "0"), moving("0.5", "0"))
    assert agrees(push[0], decimal("2", NEWTON))  # toward the far end, slowing the parting
    with pytest.raises(ValueError, match="A9.3"):
        checked_damping(decimal("-4", DAMPING))
    assert Dashpot(decimal("-4", DAMPING), source="wind").damping.value == -4.0


def test_a_drive_reads_f0_cos_omega_t_plus_phi_at_any_time():
    drive = DrivingForce(Vector2(decimal("1", NEWTON), 0.0 * NEWTON), decimal("10", PER_SECOND),
                         Quantity(0.0, DIMENSIONLESS))  # fmt: skip
    found = drive.at(decimal("100", SECOND))[0]
    assert found.lower <= math.cos(1000.0) <= found.upper and found.radius < 1e-11


def _two(separation, velocities, rest):
    system = SpringSystem([decimal("1", KILOGRAM), decimal("1", KILOGRAM)])
    reference = Vector2(decimal(separation, METRE), 0.0 * METRE)
    system.add_spring("link", Spring(decimal("100", STIFFNESS), decimal(rest, METRE)), 0, 1,
                      reference=reference if rest == "0" else None)  # fmt: skip

    def outside(positions, speeds, time):
        return [Vector2(0.0 * NEWTON, 0.0 * NEWTON) for _ in positions]

    world = SpringWorld(system, "velocity verlet", outside)
    places = [at("0", "0"), at(separation, "0")]
    speeds = [moving(*velocities[0]), moving(*velocities[1])]
    world.restart(places, speeds)
    return world, system, places, speeds


def test_two_bodies_on_a_spring_keep_their_momentum_through_a_thousand_steps():
    world, system, places, speeds = _two("1.1", [("0.3", "0.2"), ("-0.1", "0")], "1")
    start = momentum.total_momentum(list(zip(system.masses, speeds)))
    time, dt = 0.0 * SECOND, decimal("0.001", SECOND)
    for _ in range(1000):
        places, speeds, _ = world.step(time, dt)
        time = time + dt
    assert vectors_agree(momentum.total_momentum(list(zip(system.masses, speeds))), start)


def test_two_bodies_that_meet_stick_and_their_lost_kinetic_energy_is_heat():
    world, system, places, speeds = _two("0.1", [("1", "0"), ("-1", "0")], "0")
    time, dt, met = 0.0 * SECOND, decimal("0.001", SECOND), []
    while not met:
        places, speeds, met = world.step(time, dt)
        time = time + dt
    [meeting] = met
    assert meeting.members == [0, 1] and vectors_agree(speeds[0], speeds[1])
    assert speeds[0][0].lower <= 0.0 <= speeds[0][0].upper  # equal and opposite momenta
    # The kinetic energy, 1 J, and the spring's, 1/2 k d^2 = 0.5 J, all go to heat, less what
    # the step's overshoot leaves in the spring.
    assert 1.45 < meeting.heat.value <= 1.5
