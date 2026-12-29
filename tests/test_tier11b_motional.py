"""Tier 11b's motional EMF: a bar on rails, Faraday's disc, the spinning ring, the disc as a
motor, the Hall effect (docs/project/plans/archive/tier11b.md, commit 8)."""

from mathematics.core.quantity import METRE, METRE_PER_SECOND, SECOND, Quantity, agrees
from mathematics.special.angles import PI
from mathematics.geometry.vector import Vector
from mathematics.core.units_dynamics import KILOGRAM, NEWTON
from mathematics.core.units_energy import JOULE
from mathematics.core.units_rotation import RADIAN_PER_SECOND
from physics.electromagnetism.charge.units import AMPERE, ELEMENTARY_CHARGE, OHM, TESLA, VOLT
from physics.electromagnetism.induction import motional
from physics.electromagnetism.induction.ring import Ring


def m(value):
    return Quantity(value, METRE)


def brake(pull=None):
    return motional.BarOnRails(
        Quantity(0.1, KILOGRAM), m(0.2), Quantity(0.5, TESLA), Quantity(0.01, OHM),
        Quantity(2.0, METRE_PER_SECOND), pull,
    )  # fmt: skip


def test_the_bar_on_rails_slows_with_tau_0_1_s_and_coasts_0_2_m():
    bar = brake()
    assert agrees(bar.time_constant, Quantity(0.1, SECOND, radius=1e-15))
    long = Quantity(10.0, SECOND)  # e^-100: the bar has stopped to rounding
    assert agrees(bar.distance_at(long), Quantity(0.2, METRE, radius=1e-12))
    assert agrees(bar.heat_at(long), Quantity(0.2, JOULE, radius=1e-12))  # its whole kinetic energy
    assert agrees(bar.emf_at(0.0 * long), Quantity(0.2, VOLT))  # B l v0


def test_a_pulled_bar_reaches_f_tau_over_m_and_the_pulls_work_is_heat_and_motion():
    bar = brake(Quantity(1.0, NEWTON))
    assert agrees(bar.terminal_speed, Quantity(1.0, METRE_PER_SECOND))
    t = Quantity(0.37, SECOND)
    account = (
        bar.work_by_pull_at(t)
        - bar.heat_at(t)
        - (bar.kinetic_energy_at(t) - bar.kinetic_energy_at(0.0 * t))
    )
    assert agrees(account, Quantity(0.0, JOULE))


def test_the_motional_emf_round_the_bar_is_b_l_v_in_a_plane_and_in_space():
    v2 = Vector(Quantity(2.0, METRE_PER_SECOND), Quantity(0.0, METRE_PER_SECOND))
    flat = motional.motional_emf(
        Vector(m(0.0), m(0.0)),
        Vector(m(0.0), m(0.2)),
        lambda at: v2,
        lambda at: Quantity(0.5, TESLA),
    )
    assert agrees(abs(flat), Quantity(0.2, VOLT))
    v3 = Vector(*(Quantity(v, METRE_PER_SECOND) for v in (2.0, 0.0, 0.0)))
    b3 = Vector(*(Quantity(b, TESLA) for b in (0.0, 0.0, 0.5)))
    space = motional.motional_emf(
        Vector(m(0.0), m(0.0), m(0.0)), Vector(m(0.0), m(0.2), m(0.0)), lambda at: v3, lambda at: b3
    )
    assert agrees(space, -flat) or agrees(space, flat)
    assert agrees(abs(space), Quantity(0.2, VOLT))


def test_faradays_disc_gives_a_quarter_volt_by_the_closed_form_and_along_a_radius():
    b, omega, a = Quantity(0.5, TESLA), Quantity(100.0, RADIAN_PER_SECOND), m(0.1)
    assert agrees(motional.faraday_disc_emf(b, omega, a), Quantity(0.25, VOLT))
    zero = m(0.0)

    def turning(at):  # the disc's material at omega about the axle: omega z x r
        return Vector(-omega * at[1], omega * at[0])

    along = motional.motional_emf(Vector(zero, zero), Vector(a, zero), turning, lambda at: b)
    assert agrees(abs(along), Quantity(0.25, VOLT))


def test_the_spinning_ring_lags_2_78_degrees_and_its_heat_is_its_torques_work():
    ring = Ring(m(0.05), m(0.001))
    spinning = motional.SpinningRing(
        PI * m(0.05) * m(0.05), ring.resistance, ring.inductance, Quantity(0.01, TESLA),
        2.0 * PI * Quantity(50.0, RADIAN_PER_SECOND),
    )  # fmt: skip
    assert agrees(spinning.emf_amplitude, Quantity(24.674e-3, VOLT, radius=1e-6))
    assert abs(spinning.lag.value * 180.0 / PI.value - 2.78) < 0.005
    assert abs(spinning.mean_heat_rate.value - 0.176) < 0.0005
    assert agrees(spinning.mean_torque * spinning.omega, spinning.mean_heat_rate)


def test_the_disc_motor_spins_up_to_v_over_k_and_its_source_pays_for_heat_and_spin():
    motor = motional.DiscMotor(
        Quantity(0.5, TESLA), m(0.1), Quantity(0.01, OHM), Quantity(1e-3, KILOGRAM * METRE * METRE),
        Quantity(0.25, VOLT),
    )  # fmt: skip
    assert agrees(motor.top_speed, Quantity(100.0, RADIAN_PER_SECOND))
    long = 50.0 * motor.time_constant
    assert agrees(motor.current_at(long), Quantity(0.0, AMPERE, radius=1e-15))
    # At full speed the source has paid twice the spin's energy: half of it went to heat.
    assert abs(motor.heat_at(long).value / motor.kinetic_energy_at(long).value - 1.0) < 1e-9


def test_the_hall_voltage_takes_the_sign_of_the_carriers():
    current, field, n, t = (
        Quantity(1.0, AMPERE),
        Quantity(1.0, TESLA),
        8.5e28 / m(1.0) ** 3,
        m(1e-4),
    )
    electrons = motional.hall_voltage(current, field, n, -ELEMENTARY_CHARGE, t)
    holes = motional.hall_voltage(current, field, n, ELEMENTARY_CHARGE, t)
    assert electrons.value < 0.0 < holes.value
    assert agrees(holes, -electrons)
    assert abs(holes.value - 7.35e-7) < 0.01e-7  # 1 A in 1 T across 0.1 mm of copper: 0.735 uV
