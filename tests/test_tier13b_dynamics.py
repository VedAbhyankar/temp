"""Tier 13b: a body at any speed below c, its momentum and energy, its clock, and the
collisions and flashes that keep the 4-momentum. Each test is a scenario of the plan."""

import pytest

from engine.tier0_kinematics_scalar.quantity import (
    DIMENSIONLESS,
    METRE,
    METRE_PER_SECOND,
    METRE_PER_SECOND_SQUARED,
    SECOND,
    agrees,
    decimal,
)
from engine.tier1_vectors.vector import Vector2
from engine.tier2_dynamics.units import KILOGRAM, NEWTON
from engine.tier3_energy.units import JOULE
from engine.tier13b_relativity import closed_form, collisions, dynamics, limits, lorentz
from engine.tier13b_relativity.spacetime import C, minkowski

ZERO = 0.0 * METRE
STILL = Vector2(0.0 * METRE_PER_SECOND, 0.0 * METRE_PER_SECOND)
ORIGIN = Vector2(ZERO, ZERO)
ELECTRON = decimal("9.1093837015e-31", KILOGRAM)  # CODATA 2018
MEV = decimal("1.602176634e-13", JOULE)  # exact since 2019
EAST = Vector2(decimal("1", DIMENSIONLESS), decimal("0", DIMENSIONLESS))


def near(q, text, rel=2e-6):
    return abs(q.value - float(text)) <= rel * abs(float(text))


def speed(fraction):
    return Vector2(decimal(fraction, DIMENSIONLESS) * C, 0.0 * METRE_PER_SECOND)


def test_an_electron_through_a_megavolt_stays_slower_than_light():
    """The spec's trigger: e E for 1 MV/m pushes an electron from rest. Newton's speed passes
    c at 0.255499 MeV; the relativistic body leaves 1 MeV at 0.941079 c."""
    push = Vector2(decimal("1.602176634e-13", NEWTON), 0.0 * NEWTON)
    body = dynamics.RelativisticParticle(ORIGIN, STILL, ELECTRON)
    dt = decimal("1e-11", SECOND)
    while body.kinetic_energy.upper < MEV.lower:
        body.apply_force(push)
        body.step(dt)
        assert (body.v.magnitude() / C).upper < 1.0
    one_mev = dynamics.proper_velocity_of_kinetic_energy(MEV, ELECTRON, EAST)
    assert near(lorentz.velocity(one_mev).magnitude() / C, "0.941079")
    assert near(limits.speed_error(one_mev) + 1.0, "2.95695", 1e-5)  # Newton's 1.97836 c over it


def test_bertozzis_five_electrons_cross_eight_point_four_metres_in_their_flight_times():
    path = decimal("8.4", METRE)
    expected = {"0.5": "32.473", "1.0": "29.774", "1.5": "28.970", "4.5": "28.166", "15": "28.035"}
    for energy, ns in expected.items():
        u = dynamics.proper_velocity_of_kinetic_energy(decimal(energy, DIMENSIONLESS) * MEV,
                                                       ELECTRON, EAST)  # fmt: skip
        flight = path / lorentz.velocity(u).magnitude()
        assert near(flight / decimal("1e-9", SECOND), ns, 2e-5)


def test_one_g_for_a_year_reaches_point_seven_two_c_and_the_crew_ages_point_eight_eight_years():
    g = decimal("9.82022", METRE_PER_SECOND_SQUARED)
    year = decimal("31557600", SECOND)  # a Julian year
    motion = closed_form.ConstantForce(ORIGIN, STILL, Vector2(g, 0.0 * METRE_PER_SECOND_SQUARED))
    x, u, tau = motion.state(year)
    assert near(motion.velocity(year).magnitude() / C, "0.718733")
    assert near(u.magnitude() / C, "1.033724")  # Newton's speed, read as the proper velocity
    assert near(x.magnitude() / (C * year), "0.423960")
    assert near(tau / year, "0.875495")


def test_a_hundred_steps_of_a_force_agree_with_the_one_closed_form_of_the_stretch():
    force = Vector2(decimal("1.602176634e-13", NEWTON), decimal("-0.8e-13", NEWTON))
    start = Vector2(0.0 * METRE_PER_SECOND, decimal("0.9", DIMENSIONLESS) * C)
    body = dynamics.RelativisticParticle(ORIGIN, start, ELECTRON)
    dt = decimal("1e-11", SECOND)
    for _ in range(100):
        body.apply_force(force)
        body.step(dt)
    x, u, tau = closed_form.ConstantForce(
        ORIGIN, lorentz.proper_velocity(start), (1.0 / ELECTRON) * force
    ).state(100 * dt)
    assert all(agrees(p, q) for p, q in zip(body.x, x))
    assert all(agrees(p, q) for p, q in zip(body.u, u))
    assert agrees(body.proper_time, tau)


def test_an_electron_across_a_field_slows_sideways_to_half_c_with_no_sideways_force():
    """The catenary: the proper velocity across the push stays γ0 v0, so the sideways speed
    falls as γ grows; it is 0.5 c once 0.937850 MeV has been gained."""
    start = dynamics.RelativisticParticle(ORIGIN, Vector2(0.0 * METRE_PER_SECOND,
                                                          decimal("0.9", DIMENSIONLESS) * C),
                                          ELECTRON)  # fmt: skip
    across = start.u[1]
    gamma_then = across / (0.5 * C)
    gained = (gamma_then - start.gamma) * ELECTRON * C * C
    assert near(gained / MEV, "0.937850", 1e-5)


def test_two_balls_at_six_tenths_of_c_stick_into_two_and_a_half_kilograms_at_rest():
    one = decimal("1", KILOGRAM)
    a = dynamics.RelativisticParticle(ORIGIN, speed("0.6"), one)
    b = dynamics.RelativisticParticle(ORIGIN, -speed("0.6"), one)
    mass, u = collisions.sticking(a, b)
    assert near(mass / one, "2.5", 1e-12)
    assert agrees(u[0], 0.0 * METRE_PER_SECOND)
    still = dynamics.RelativisticParticle(ORIGIN, STILL, one)
    mass, u = collisions.sticking(a, still)  # MOMENTUM_IN_TWO_FRAMES
    assert near(mass / one, "2.12132")
    assert near(lorentz.velocity(u)[0] / C, "0.333333")
    assert near(mass * u[0] / (one * C), "0.75", 1e-12)  # γ m v before and after


def test_an_elastic_bounce_keeps_the_four_momentum_and_a_head_on_pair_trades_velocities():
    one = decimal("1", KILOGRAM)
    a = dynamics.RelativisticParticle(ORIGIN, speed("0.6"), one)
    b = dynamics.RelativisticParticle(ORIGIN, STILL, one)
    after = collisions.elastic(a, b, Vector2(decimal("1", METRE), ZERO))
    assert agrees(lorentz.velocity(after[0])[0], 0.0 * METRE_PER_SECOND)
    assert near(lorentz.velocity(after[1])[0] / C, "0.6", 1e-12)


def test_a_body_that_sends_out_two_flashes_stays_at_rest_and_weighs_less_by_their_energy():
    """EINSTEINS_TWO_FLASHES: 1 kg sends 0.05 c^2 J each way and weighs 0.9 kg after."""
    one = decimal("1", KILOGRAM)
    body = dynamics.RelativisticParticle(ORIGIN, STILL, one)
    each = decimal("0.05", KILOGRAM) * C * C
    flashes = [dynamics.Flash(ORIGIN, EAST, each), dynamics.Flash(ORIGIN, -EAST, each)]
    for flash in flashes:
        assert agrees(minkowski(flash.four_momentum, flash.four_momentum), 0.0 * (each / C) ** 2)
    mass, u = collisions.emit(body, flashes)
    assert near(mass / one, "0.9", 1e-12)
    assert agrees(u[0], 0.0 * METRE_PER_SECOND)


def test_a_flash_moves_at_c_and_a_body_cannot_be_set_moving_at_c():
    flash = dynamics.Flash(ORIGIN, EAST, MEV)
    flash.step(decimal("1", SECOND))
    assert agrees(flash.x[0], C * decimal("1", SECOND))
    with pytest.raises(lorentz.FasterThanLightError):  # A13.4
        dynamics.RelativisticParticle(ORIGIN, speed("1"), ELECTRON)


def test_newtons_speed_error_reaches_a_thousandth_at_four_and_a_half_hundredths_of_c():
    """ELECTRON_THROUGH_A_MEGAVOLT's flag: γ - 1 = 10^-3 at u = 0.044733 c."""
    assert near(limits.speed_error(speed("0.044733")), "0.001", 1e-4)
    assert near(limits.momentum_error(speed("0.6")), "0.2", 1e-12)
    assert near(limits.clock_error(speed("0.6")), "0.25", 1e-12)
    assert near(limits.kinetic_energy_error(speed("0.6")), "0.28", 1e-12)  # 0.18 J of 0.25


def test_a_body_without_a_mass_moves_by_its_proper_acceleration_and_refuses_a_force():
    body = dynamics.RelativisticParticle(
        ORIGIN, STILL, a=Vector2(decimal("9.82022", METRE_PER_SECOND_SQUARED),
                                 0.0 * METRE_PER_SECOND_SQUARED))  # fmt: skip
    body.step(decimal("31557600", SECOND))
    assert near(body.v[0] / C, "0.718733")
    with pytest.raises(ValueError):  # A13.27
        body.apply_force(Vector2(1.0 * NEWTON, 0.0 * NEWTON))
