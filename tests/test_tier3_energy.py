"""Tier 3: work, energy and power, as diagnostics of the motion.

A ball dropped from 20 m keeps the m g h it started with, kinetic plus potential, at
every step, within the ranges the step declares. A 1 kg block pushed by 5 N for 2 s
across a frictionless floor gains 50 J, the work F · d, and ends at 50 W, the power F · v.
Forward Euler's energy drifts up by ½ m g² t dt, 100 times more at dt = 0.1 s than at
0.001 s, and its range still holds the starting energy. The energy functions read a
particle and leave it as it was. A joule is a newton metre, and a watt a joule per second.
"""

from fractions import Fraction

import pytest

from engine.tier0_kinematics_scalar.quantity import (
    METRE,
    METRE_PER_SECOND,
    METRE_PER_SECOND_SQUARED,
    SECOND,
    DimensionError,
    Quantity,
    agrees,
    decimal,
)
from engine.tier1_vectors.vector import Vector2
from engine.tier2_dynamics import closed_form
from engine.tier2_dynamics.particle import Particle
from engine.tier2_dynamics.units import KILOGRAM, NEWTON
from engine.tier3_energy import energy
from engine.tier3_energy.units import JOULE, WATT

MS, MS2 = METRE_PER_SECOND, METRE_PER_SECOND_SQUARED
EARTH = Vector2(0.0 * MS2, decimal("-9.8", MS2))
GROUND = Vector2(0.0 * METRE, 0.0 * METRE)


def dropped(height="20", mass="2"):
    return Particle(
        x=Vector2(0.0 * METRE, decimal(height, METRE)),
        v=Vector2(0.0 * MS, 0.0 * MS),
        mass=decimal(mass, KILOGRAM),
    )


def fall(ball, dt, steps):
    for _ in range(steps):
        ball.apply_force(closed_form.weight(ball.mass, EARTH))
        ball.step(dt)


def test_a_joule_is_a_newton_metre_and_a_watt_a_joule_per_second():
    assert JOULE == NEWTON * METRE and str(JOULE) == "kg m^2/s^2"
    assert WATT == JOULE / SECOND and str(WATT) == "kg m^2/s^3"


def test_a_2kg_ball_dropped_from_20m_holds_its_392J_at_every_step_kinetic_plus_potential():
    ball = dropped()
    start = energy.total_mechanical_energy(ball, EARTH, GROUND)
    assert agrees(start, decimal("392", JOULE))  # m g h = 2 x 9.8 x 20
    for _ in range(202):  # to the ground, 2.02 s at 10 ms
        fall(ball, decimal("0.01", SECOND), 1)
        assert agrees(energy.total_mechanical_energy(ball, EARTH, GROUND), start)
    at_ground = energy.kinetic_energy(ball)
    assert agrees(at_ground + energy.gravitational_pe(ball, EARTH, GROUND), decimal("392", JOULE))
    assert at_ground.value > 390.0  # nearly all of it kinetic, the ball at the ground


def test_after_one_small_step_the_kinetic_energy_gained_is_m_g_times_the_height_fallen():
    ball = dropped()
    top = ball.x
    dt = decimal("0.001", SECOND)
    fall(ball, dt, 1)
    # Euler moved it at its starting velocity, zero, and declares the ½ g dt² it fell
    fallen = top[1] - ball.x[1]
    gained = energy.kinetic_energy(ball)
    assert agrees(gained, ball.mass * decimal("9.8", MS2) * fallen)
    exact = Fraction(1, 2) * 2 * (Fraction("9.8") * Fraction(dt.value)) ** 2
    assert abs(Fraction(gained.value) - exact) <= Fraction(gained.radius)


def test_work_force_dot_displacement_on_a_frictionless_floor_is_the_kinetic_energy_gained():
    block = Particle(
        x=Vector2(0.0 * METRE, 0.0 * METRE),
        v=Vector2(0.0 * MS, 0.0 * MS),
        mass=decimal("1", KILOGRAM),
    )
    push = Vector2(decimal("5", NEWTON), 0.0 * NEWTON)
    start, before = block.x, energy.kinetic_energy(block)
    for _ in range(200):
        block.apply_force(push)
        block.step(decimal("0.01", SECOND))
    done = energy.work(push, block.x - start)
    gained = energy.kinetic_energy(block) - before

    assert done.dimension == JOULE and agrees(done, gained) and agrees(gained, 50.0 * JOULE)
    assert agrees(energy.power(push, block.v), decimal("50", WATT))
    # Euler's displacement is short by its declared error, and so its work is too:
    assert done.value < 50.0 < done.upper


def test_eulers_energy_drifts_up_as_half_m_g_squared_t_dt_100_times_more_at_0_1s_than_0_001s():
    drifts = {}
    for dt_text, steps in (("0.1", 1000), ("0.001", 100_000)):
        ball = dropped(mass="1")
        start = energy.total_mechanical_energy(ball, EARTH, GROUND)
        fall(ball, decimal(dt_text, SECOND), steps)  # 100 s of falling
        now = energy.total_mechanical_energy(ball, EARTH, GROUND)
        drifts[dt_text] = now.value - start.value
        expected = 0.5 * 9.8**2 * 100.0 * float(dt_text)  # 480.2 J and 4.802 J
        assert abs(drifts[dt_text] - expected) < 1e-6 * expected
        assert agrees(now, start)  # the declared range still holds the energy it started with

    # rounding over 100 000 steps moves the fine drift by about 1e-6 J of its 4.8 J
    assert drifts["0.1"] > 0.0 and abs(drifts["0.1"] / drifts["0.001"] - 100.0) < 1e-3


def test_potential_energy_is_zero_at_the_reference_and_grows_with_height_in_the_field():
    ball = dropped(height="10")
    assert agrees(energy.gravitational_pe(ball, EARTH, GROUND), decimal("196", JOULE))
    level = Vector2(0.0 * METRE, decimal("10", METRE))
    assert agrees(energy.gravitational_pe(ball, EARTH, level), 0.0 * JOULE)
    moon = Vector2(0.0 * MS2, decimal("-1.62", MS2))
    assert agrees(energy.gravitational_pe(ball, moon, GROUND), decimal("32.4", JOULE))


def test_energy_is_a_diagnostic_it_reads_a_particle_and_never_moves_it():
    ball = dropped()
    ball.apply_force(Vector2(decimal("1", NEWTON), 0.0 * NEWTON))
    state = (ball.x, ball.v, ball.net_force)
    energy.kinetic_energy(ball)
    energy.gravitational_pe(ball, EARTH, GROUND)
    energy.total_mechanical_energy(ball, EARTH, GROUND)
    assert all(now is then for now, then in zip((ball.x, ball.v, ball.net_force), state))


def test_energies_are_refused_for_the_wrong_kinds_of_quantity():
    ball = dropped()
    with pytest.raises(DimensionError):
        energy.work(Vector2(decimal("1", MS2), 0.0 * MS2), ball.x)  # an acceleration is no force
    with pytest.raises(DimensionError):
        # a position is no velocity
        energy.power(Vector2(decimal("1", NEWTON), 0.0 * NEWTON), ball.x)
    with pytest.raises(DimensionError):
        energy.gravitational_pe(ball, Vector2(decimal("1", NEWTON), 0.0 * NEWTON), GROUND)


def test_a_body_with_a_mass_reports_its_kinetic_energy():
    ball = dropped()
    fall(ball, decimal("0.01", SECOND), 100)
    readings = ball.telemetry()

    assert "kinetic energy" in readings
    assert agrees(readings["kinetic energy"], energy.kinetic_energy(ball))
    assert list(readings)[:6] == [
        "position",
        "velocity",
        "acceleration",
        "speed",
        "mass",
        "net force",
    ]


def test_a_kinetic_energy_is_never_below_zero_where_a_velocity_is_uncertain():
    # audit Sprint 8 (D1, A3.3): the exact range of 1/2 m x^2 over x in [-1, 1] is [0, 1/2] J,
    # and over x in [1, 3] it is [1/2, 9/2] J (both exact, the inputs binary64 and exact).
    mass = Quantity(1.0, KILOGRAM)
    still = Vector2(Quantity(0.0, METRE_PER_SECOND, radius=1.0), Quantity(0.0, METRE_PER_SECOND))
    k = energy.kinetic(mass, still)
    assert k.lower >= 0.0
    assert Fraction(k.upper) >= Fraction(1, 2)
    moving = Vector2(Quantity(2.0, METRE_PER_SECOND, radius=1.0), Quantity(0.0, METRE_PER_SECOND))
    k = energy.kinetic(mass, moving)
    assert Fraction(k.lower) <= Fraction(1, 2) and k.lower >= 0.4999
    assert Fraction(k.upper) >= Fraction(9, 2)
    # A2.2 bent: a negative mass's energy is at or below zero over the same velocities
    bent = energy.kinetic(Quantity(-1.0, KILOGRAM), moving, signs="either")
    assert bent.upper <= 0.0
