"""Tier 11b's circuits: Faraday's ring in air, a coil's current rising, a capacitor through a
resistor, the LC slosh and the RLC loop as Tier 9's oscillator, each simulated by Kirchhoff's
voltage law and checked against its closed form."""

import pytest

from engine.tier0_kinematics_scalar.quantity import (
    DIMENSIONLESS,
    METRE,
    SECOND,
    Quantity,
    agrees,
)
from engine.tier1_vectors.angles import PI
from engine.tier9_oscillation import closed_form
from engine.tier11a_charge.units import AMPERE, FARAD, HENRY, OHM, VOLT
from engine.tier11b_induction import circuit
from engine.tier11b_induction.network import CoupledCircuits, check_positive_definite
from engine.tier11b_induction.ring import Ring


def m(value):
    return Quantity(value, METRE)


def s(value):
    return Quantity(value, SECOND)


def volts(value):
    return Quantity(value, VOLT)


L1, C1 = Quantity(1e-3, HENRY), Quantity(1e-6, FARAD)
NO_R = Quantity(0.0, OHM)


def test_faradays_ring_gives_equal_and_opposite_pulses_at_make_and_break():
    # D11b.1 rebuilt in air: two coaxial copper rings 5 cm in radius, 5 cm apart; a battery
    # of 1 mV in the first, made at t = 0 and broken at 2 ms. The galvanometer in the second
    # reads the charge that passes: -M dI1 / R2 at the make, +M dI1 / R2 at the break.
    first, second = Ring(m(0.05), m(0.001)), Ring(m(0.05), m(0.001))
    battery = lambda t: volts(1e-3 if t.value < 2e-3 else 0.0)  # noqa: E731
    pair = CoupledCircuits.of_coaxial_rings(
        [first, second], [m(0), m(0.05)], sources=[battery, None]
    )
    h = s(1e-6)
    for _ in range(2000):
        pair.step(h)
    made = pair.charge_passed[1]
    expected = -pair.inductance[0][1] * pair.currents[0] / second.resistance
    assert abs((made - expected).value) < 1e-3 * abs(expected.value)  # -8.31 uC
    assert abs(pair.currents[1].value) < 1e-5  # none while the battery's current is steady
    for _ in range(2000):
        pair.step(h)
    assert abs(pair.charge_passed[1].value) < 1e-4 * abs(made.value)  # the break undoes it
    supplied = pair.supplied - pair.heat
    assert abs((pair.energy() - supplied).value) < 1e-12 * pair.supplied.value


def test_an_inductance_matrix_that_may_not_be_positive_definite_is_refused():
    big = Quantity(2e-6, HENRY)
    with pytest.raises(ValueError):
        check_positive_definite([[Quantity(1e-6, HENRY), big], [big, Quantity(1e-6, HENRY)]])


def test_a_rings_current_rises_to_emf_over_r_with_its_time_constant():
    ring = Ring(m(0.05), m(0.001))
    alone = CoupledCircuits([[ring.inductance]], [ring.resistance], sources=[lambda t: volts(1e-3)])
    h, steps = s(1e-6), 1000
    for _ in range(steps):
        alone.step(h)
    exact = circuit.rl_current(Quantity(0.0, AMPERE), ring.resistance, ring.inductance, h * steps,
                               emf=volts(1e-3))  # fmt: skip
    assert abs((alone.currents[0] - exact).value) < 1e-5 * exact.value
    settled = volts(1e-3) / ring.resistance  # 0.58000 A, holding (1/2) L I^2 = 44.826 nJ
    assert agrees(
        0.5 * ring.inductance * settled * settled, Quantity(44.826e-9, alone.heat.dimension, 5e-11)
    )


def test_a_capacitor_discharges_through_a_resistor_as_e_to_the_minus_t_over_rc():
    r = Quantity(1000.0, OHM)
    tiny = Quantity(1e-9, HENRY)  # a loop's own inductance, far below R^2 C
    loop = CoupledCircuits([[tiny]], [r], elastances=[1.0 / C1], charges=[C1 * volts(1.0)])
    for _ in range(1000):
        loop.step(s(1e-6))
    exact = circuit.rc_charge(C1 * volts(1.0), r, C1, s(1e-3))  # e^-1 of 1 uC
    assert abs((loop.charges[0] - exact).value) < 1e-5 * exact.value


def test_the_lc_slosh_runs_at_5_03292_khz_and_keeps_its_energy():
    omega0, _ = circuit.series_rlc(L1, NO_R, C1)
    assert agrees(omega0 / (2.0 * PI), Quantity(5032.92, omega0.dimension, 0.01))
    loop = CoupledCircuits([[L1]], [NO_R], elastances=[1.0 / C1], charges=[C1 * volts(1.0)])
    start = loop.energy()
    for _ in range(2000):
        loop.step(s(1e-7))
    exact_q, _ = circuit.rlc(C1 * volts(1.0), Quantity(0.0, AMPERE), L1, NO_R, C1, s(2e-4))
    # implicit midpoint lags in phase by (omega h)^2/12 per radian: 6.3 rad, omega h = 3.2e-3
    assert abs((loop.charges[0] - exact_q).value) < 1e-8
    assert abs((loop.energy() - start).value) < 1e-12 * start.value


def test_the_rlc_loop_is_tier_9s_damped_oscillator_with_q_3_1623():
    r = Quantity(10.0, OHM)
    assert agrees(circuit.quality_factor(L1, r, C1), Quantity(3.1623, DIMENSIONLESS, 1e-4))
    _, gamma = circuit.series_rlc(L1, r, C1)
    assert agrees(1.0 / gamma, s(2e-4).widened_by(s(1e-12)))  # the amplitude's 2L/R
    loop = CoupledCircuits([[L1]], [r], elastances=[1.0 / C1], charges=[C1 * volts(1.0)])
    for _ in range(2000):
        loop.step(s(1e-7))
    exact_q, exact_i = circuit.rlc(C1 * volts(1.0), Quantity(0.0, AMPERE), L1, r, C1, s(2e-4))
    assert abs((loop.charges[0] - exact_q).value) < 1e-8
    assert abs((loop.currents[0] - exact_i).value) < 1e-4 * 1e-3 * 31.6


def test_a_driven_loops_resonance_is_tier_9s_with_the_elements_renamed():
    r, emf = Quantity(10.0, OHM), volts(1.0)
    omega0, gamma = circuit.series_rlc(L1, r, C1)
    for share in (0.5, 1.0, 2.0):
        drive = omega0 * share
        current, _ = circuit.driven_current(emf, drive, L1, r, C1)
        p, q = closed_form.driven_response(emf / L1, drive, omega0, gamma)  # charge's P and Q
        assert agrees(current * current, drive * drive * (p * p + q * q))  # I = Omega |q|
    peak, phase = circuit.driven_current(emf, omega0, L1, r, C1)
    assert agrees(peak, emf / r) and abs(phase.value) < 1e-12  # at resonance, EMF/R in phase
