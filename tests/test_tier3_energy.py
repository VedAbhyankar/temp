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


# --- Re-opened at Tier 11c: the field's energy, and what it radiated (A3.5) -----------------


def test_electrons_and_their_field_in_a_closed_box_keep_their_summed_energy():
    # A sheet of 2e14 electrons per square metre, e = 1.602176634e-19 C exact and m_e =
    # 9.1093837015(28)e-31 kg (CODATA 2018), set moving at 1e6 m/s between two perfectly
    # conducting walls 0.297 m apart. The carriers' energy, mu v^2 / 2 from their velocity,
    # and the field's, from the grid's E and B, are computed apart. In 1200 steps, 15.6 ns,
    # the carriers give up to 84% of their 9.11e-5 J/m^2 to the field and take it back;
    # the sum's change lies within its proven bound of 8.8e-13 J/m^2 (A3.5, A11.82)
    from engine.tier11c_fields_that_move.cavity import ChargedSheetInCavity
    from engine.tier11c_fields_that_move.yee import YeeGrid

    n, e, m_e = 2e14, 1.602176634e-19, 9.1093837015e-31
    grid = YeeGrid((38,), 2.0**-7, 0.5, boundary="conducting", polarization="in plane")
    box = ChargedSheetInCavity(grid, (12,), 1, -n * e, n * m_e, 1e6)
    lowest = 1.0
    for _ in range(1200):
        box.step()
        lowest = min(lowest, float(box.kinetic_exact() / box.start))
    found = box.reading()
    start = found["carriers_at_start"].value
    assert 9.10e-5 < start < 9.12e-5 and lowest < 0.17  # the energy moved, most of it
    assert found["holds"] and found["change"].lower <= 0.0 <= found["change"].upper
    assert found["bound"] < 1e-12 and found["bound"] < 1e-8 * start
    total = energy.energy_counting_field(
        found["carriers"] - found["carriers_at_start"],
        found["field"] - found["field_at_start"],
        0.0 * found["field"],  # a closed box radiates nothing out of the region
    )
    assert total.lower <= 0.0 <= total.upper  # with eps0's measured share as the field's range


def test_a_push_that_reads_e_and_v_at_different_times_breaks_the_boxs_sum():
    # The same box with the explicit push, v^(n+1) = v^n + (q dt / mu) E^(n+1) and the kick
    # from v^n: after 300 steps the sum has moved 7.3e-7 J/m^2, past its bound by seven
    # powers of ten, so the check sees a coupling that does not keep energy (A3.5, A11.82)
    from engine.tier11c_fields_that_move.cavity import ChargedSheetInCavity
    from engine.tier11c_fields_that_move.yee import YeeGrid

    class Explicit(ChargedSheetInCavity):
        def step(self):
            self.account.step({self.key: float(self.b * self.v)})
            self.v = self.v + 2 * self.a * self.grid.E[self.key[0]][self.key[1]]

    n, e, m_e = 2e14, 1.602176634e-19, 9.1093837015e-31
    grid = YeeGrid((38,), 2.0**-7, 0.5, boundary="conducting", polarization="in plane")
    box = Explicit(grid, (12,), 1, -n * e, n * m_e, 1e6)
    for _ in range(300):
        box.step()
    found = box.reading()
    assert not found["holds"] and abs(found["change"].value) > 1e6 * found["bound"]


def test_energy_radiated_is_never_negative_and_shares_the_ledgers_unit():
    one = decimal("1", JOULE)
    assert energy.energy_counting_field(one, one, decimal("0", JOULE)).value == 2.0
    with pytest.raises(ValueError):
        energy.energy_counting_field(one, one, decimal("-0.5", JOULE))  # surely negative
    with pytest.raises(DimensionError):
        energy.energy_counting_field(one, decimal("1", WATT), one)
