"""Tier 9's contact springs: a push between bodies that touch, by Hooke's law or Hertz's.

A contact of 10^6 N/m pressed 1 mm pushes its two ends apart with 1000 N and stores 0.5 J;
apart it gives nothing, and it never pulls. Hertz's contact of modulus 10^9 Pa and radius
5 mm pressed 0.1 mm pushes with (4/3) E sqrt(R d) d = 94.28 N. Where the distance's range
holds the moment of touching, the force's range runs from zero (A9.12).

Two equal balls on a contact spring exchange their velocities exactly, as Tier 4's elastic
collision does. Three do not: a push travels through the middle ball and the first ball
rebounds, so three part at (-0.130, 0.150, 0.980) v under Hooke's law, momentum and energy
kept, whatever the stiffness or the mass.
"""

import pytest

from engine.tier0_kinematics_scalar.quantity import (
    METRE,
    METRE_PER_SECOND,
    SECOND,
    Quantity,
    agrees,
    decimal,
)
from engine.tier1_vectors.vector import Vector2
from engine.tier2_dynamics.units import KILOGRAM, NEWTON
from engine.tier3_energy.units import JOULE
from engine.tier9_oscillation.spring import ContactSpring
from engine.tier9_oscillation.stepping import SpringWorld
from engine.tier9_oscillation.system import SpringSystem
from engine.tier9_oscillation.units import STIFFNESS

PASCAL = NEWTON / (METRE * METRE)
REACH = decimal("0.02", METRE)


def at(x):
    return Vector2(decimal(x, METRE), 0.0 * METRE)


def test_a_contact_spring_pushes_while_pressed_gives_nothing_apart_and_never_pulls():
    contact = ContactSpring.hooke(decimal("1000000", STIFFNESS), REACH)
    push = contact.pull(at("0"), at("0.019"))
    assert agrees(push[0], decimal("-1000", NEWTON))
    assert agrees(contact.energy(decimal("0.019", METRE)), decimal("0.5", JOULE))
    assert contact.pull(at("0"), at("0.021"))[0].value == 0.0
    assert contact.energy(decimal("0.03", METRE)).value == 0.0
    touching = contact.push(Quantity(0.02, METRE, 1e-6))
    assert touching.lower <= 0.0 and touching.upper >= 1.0  # A9.12: from zero to k d
    with pytest.raises(ValueError, match="A9.12"):
        ContactSpring.hooke(decimal("-1", STIFFNESS), REACH)
    with pytest.raises(ValueError, match="A9.12"):
        ContactSpring("glue", REACH, decimal("1", STIFFNESS))


def test_hertzs_contact_pushes_with_four_thirds_e_root_r_d_times_d():
    contact = ContactSpring.hertz(decimal("1000000000", PASCAL), decimal("0.005", METRE), REACH)
    push = contact.push(decimal("0.0199", METRE))
    assert abs(push.value - 94.2809) < 1e-3 and push.radius < 1e-9
    stored = contact.energy(decimal("0.0199", METRE))
    assert abs(stored.value - 3.77124e-3) < 1e-8


def cradle(count, law, steps):
    """`count` balls of 0.1 kg in a row on contact springs, the first arriving at 1 m/s."""
    system = SpringSystem([decimal("0.1", KILOGRAM)] * count)
    for j in range(count - 1):
        if law == "hooke":
            contact = ContactSpring.hooke(decimal("1000000", STIFFNESS), REACH)
        else:
            contact = ContactSpring.hertz(
                decimal("1000000000", PASCAL), decimal("0.005", METRE), REACH
            )
        system.add_contact(f"contact {j + 1}", contact, j, j + 1)
    still = Vector2(0.0 * NEWTON, 0.0 * NEWTON)
    world = SpringWorld(system, "velocity verlet", lambda x, v, t: [still] * count)
    places = [at("-0.0002")] + [Vector2(REACH * float(j), 0.0 * METRE) for j in range(1, count)]
    rest = Vector2(0.0 * METRE_PER_SECOND, 0.0 * METRE_PER_SECOND)
    speeds = [Vector2(decimal("1", METRE_PER_SECOND), 0.0 * METRE_PER_SECOND)] + [rest] * (
        count - 1
    )
    world.restart(places, speeds)
    time, dt = Quantity(0.0, SECOND), decimal("0.000005", SECOND)
    for _ in range(steps):
        places, speeds, _ = world.step(time, dt)
        time = time + dt
    return system, places, speeds


def test_two_equal_balls_on_a_contact_spring_exchange_their_velocities():
    _, _, speeds = cradle(2, "hooke", 260)
    assert agrees(speeds[0][0], 0.0 * METRE_PER_SECOND)
    assert agrees(speeds[1][0], decimal("1", METRE_PER_SECOND))


def test_three_balls_part_at_minus_0_130_0_150_0_980_keeping_momentum_and_energy():
    system, places, speeds = cradle(3, "hooke", 500)
    for speed, expected in zip(speeds, (-0.1303, 0.1502, 0.9800)):
        assert abs(speed[0].value - expected) < 5e-4 and speed[0].radius < 1e-4
    momentum = sum(v[0].value for v in speeds) * 0.1
    kinetic = Quantity(0.0, JOULE)
    for v in speeds:
        kinetic = kinetic + v.dot(v) * decimal("0.05", KILOGRAM)
    assert abs(momentum - 0.1) < 1e-9 and agrees(kinetic, decimal("0.05", JOULE))
    assert system.energy(places).value == 0.0  # A9.12: apart, nothing is stored


def test_a_ball_on_a_soft_floor_stays_in_contact_0_105593_s_in_the_scene():
    from simulation import presets, readings

    scene = presets.load(presets.find_preset("SOFT_FLOOR"))
    scene.stop_at_time(decimal("0.45", SECOND))
    assert scene.run()
    crossings = [row for row in readings.event_rows(scene) if row["watch"].endswith("y = 0 m")]
    assert len(crossings) == 2
    first, second = (row["window"]["value"] for row in crossings)
    assert abs(second - first - 0.105593) < 0.0005 + 1e-9  # the two windows' half-widths
    assert readings.system(scene)["energy_kept"] is True
