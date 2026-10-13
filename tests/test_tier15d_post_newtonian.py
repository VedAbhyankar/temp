"""Tier 15d's post-Newtonian time to coalescence to 3.5PN, checked at small and large speeds.

Trigger (Tier 15d, slice 3): the leading (quadrupole) order of the time to coalescence cannot say whether GW150914's
rise is consistent with general relativity once v/c reaches the first post-Newtonian correction. The series to 3.5PN
must reproduce the leading order where v/c is small, and must show its own breakdown where successive terms stop
decreasing: GW150914 at 35 Hz (v/c about 0.34) and at 100 Hz (v/c about 0.48).

Coefficients: Blanchet, Living Rev. Relativ. 17, 2 (2014), arXiv:1310.1528 (read 2026-10-12), Eq. (xtau), the
inversion x(tau) -> tau(x) to 3.5PN, done exactly in rational arithmetic (see docs/tier_notes/tier15d.md). The 1PN and
1.5PN coefficients are checked against chirp.py's first_corrections, which was derived separately.

Scope: quasi-circular orbits, point masses, no spin (A15d.4). Not in this tier: spin-orbit and spin-spin terms,
the merger and ringdown, and numerical relativity. The merger is where the series stops and numerical relativity
starts: that is Phase B's trigger, not this tier's.
"""

import math

import pytest

from engine.tier0_kinematics_scalar.quantity import DIMENSIONLESS, Quantity
from engine.tier5_gravitation.units import SIGMAS
from engine.tier15d_waves.chirp import (
    BREAKDOWN_V_OVER_C,
    HERTZ,
    first_corrections,
    time_to_coalescence,
)
from engine.tier15d_waves.post_newtonian import (
    LOG_COEFFICIENT_3PN,
    ORDERS,
    breakdown_order,
    coefficient,
    combined_uncertainty,
    leading_model_sigma,
    partial_sums,
    settled_sum,
    time_to_coalescence_series,
    velocity_over_c_pn,
)
from simulation.datasets.gw150914 import detector_chirp_mass, detector_masses

ETA_GW150914 = 36.0 * 29.0 / (36.0 + 29.0) ** 2  # the symmetric mass ratio from the central masses, 0.2471
EQUAL_MASS_ETA = 0.25


def test_the_coefficients_are_the_reviews_inverted_series_at_equal_masses_and_at_test_mass_limit():
    """Eq. (xtau) inverted (LRR 2014): 1PN 743/252 + 11η/3; 1.5PN −32π/5; 2PN 3058673/508032 + 5429η/504 +
    617η²/72; 2.5PN π(−7729/252 + 13η/3); 3.5PN π(−15419335/127008 − 75703η/756 + 14809η²/378)."""
    assert coefficient(1, 0.25) == pytest.approx(743.0 / 252.0 + 11.0 / 12.0, rel=1e-14)
    assert coefficient(1.5, 0.25) == pytest.approx(-32.0 * math.pi / 5.0, rel=1e-14)
    assert coefficient(2, 0.1) == pytest.approx(3058673.0 / 508032.0 + 5429.0 / 5040.0 + 617.0 / 7200.0, rel=1e-14)
    assert coefficient(2, 0.25) == pytest.approx(3058673.0 / 508032.0 + 5429.0 / 2016.0 + 617.0 / 1152.0, rel=1e-14)
    assert coefficient(2.5, 0.2) == pytest.approx(math.pi * (-7729.0 / 252.0 + 13.0 * 0.2 / 3.0), rel=1e-14)
    assert coefficient(3.5, 0.2) == pytest.approx(
        math.pi * (-15419335.0 / 127008.0 - 75703.0 * 0.2 / 756.0 + 14809.0 * 0.04 / 378.0), rel=1e-14
    )
    assert LOG_COEFFICIENT_3PN == pytest.approx(6848.0 / 105.0, rel=1e-14)  # the ln v term at 3PN, Eq. (xtau)
    assert ORDERS == (0, 1, 1.5, 2, 2.5, 3, 3.5)


def test_the_1pn_and_1_5pn_coefficients_agree_with_the_leading_order_module_s_own_derivation():
    """chirp.py's first_corrections was derived by hand from the same review: the two must agree at equal masses."""
    mass, f = 30.6, 35.0
    one_pn, tail = first_corrections(mass, f)
    series = partial_sums(EQUAL_MASS_ETA, _equal_mass_speed(mass, f))
    assert series[1].value - series[0].value == pytest.approx(one_pn, rel=1e-12)
    assert series[2].value - series[1].value == pytest.approx(tail, rel=1e-12)


def _equal_mass_speed(mass, f):
    """v/c at equal masses from the detector-frame chirp mass (the total mass M = 4^(3/5) 𝓜)."""
    from engine.tier15d_waves.chirp import velocity_over_c

    return velocity_over_c(mass, f)


def test_at_v_over_c_of_0_01_every_order_agrees_with_leading_order_to_the_size_of_its_first_term():
    """A15d.4 at small speed: every partial sum differs from the leading order by no more than the first term,
    |c_1| v², and the increments shrink order by order."""
    v = 0.01
    sums = partial_sums(ETA_GW150914, v)
    first = abs(coefficient(1, ETA_GW150914)) * v**2
    for row in sums[1:]:
        assert abs(row.value - 1.0) <= 1.01 * first
    increments = [abs(b.value - a.value) for a, b in zip(sums, sums[1:])]
    assert all(later < earlier for earlier, later in zip(increments, increments[1:]))
    assert all(row.settled for row in sums)


def test_gw150914_at_35_hz_the_partial_sums_from_0pn_to_3_5pn_are_reported_and_only_1pn_settles():
    """The partial sums of τ(35 Hz) with the detector-frame 𝓜 and η from the central masses (v/c = 0.337):
    0PN 0.165 s, 1PN 0.237 s, 1.5PN 0.111 s, and the later orders. The 1.5PN term (−0.77) is larger than the 1PN
    term (+0.44), so only 0PN and 1PN settle: the series' own breakdown is at 1.5PN."""
    mass = detector_chirp_mass()
    f = Quantity(35.0, HERTZ)
    rows = partial_sums(ETA_GW150914, _gw150914_speed(35.0))
    assert [row.order for row in rows] == list(ORDERS)
    assert [row.settled for row in rows] == [True, True, False, False, False, False, False]
    tau_lead = time_to_coalescence(mass, f, bound=BREAKDOWN_V_OVER_C).value
    assert tau_lead == pytest.approx(0.165, abs=0.001)
    assert tau_lead * rows[1].value == pytest.approx(0.237, abs=0.001)
    assert tau_lead * rows[2].value == pytest.approx(0.110, abs=0.001)  # 0.111 s in the old notes, equal-mass η
    assert breakdown_order(ETA_GW150914, _gw150914_speed(35.0)) == 1


def test_a_settled_partial_sum_is_returned_and_an_unsettled_one_is_refused_by_a15d_4():
    """A15d.4: the series refuses a value beyond the order where its successive terms stop decreasing."""
    v = _gw150914_speed(35.0)
    assert settled_sum(ETA_GW150914, v, 1) == pytest.approx(partial_sums(ETA_GW150914, v)[1].value, rel=1e-14)
    with pytest.raises(ValueError, match="A15d.4"):
        settled_sum(ETA_GW150914, v, 1.5)


def test_at_100_hz_the_series_stops_converging_at_1_5pn():
    """At 100 Hz, v/c = 0.478: the 1PN term is 0.88 of the leading term (decreasing) and the 1.5PN term 2.2 of it
    (increasing). The series stops converging at 1.5PN; 1.5PN and every later order are refused."""
    v = _gw150914_speed(100.0)
    assert 0.47 < v < 0.49
    assert breakdown_order(ETA_GW150914, v) == 1
    rows = partial_sums(ETA_GW150914, v)
    one_pn_term = rows[1].value - rows[0].value
    tail_term = rows[2].value - rows[1].value
    assert abs(one_pn_term) < 1.0 and abs(tail_term) > abs(one_pn_term)  # 1PN decreases, 1.5PN does not
    assert not rows[2].settled
    with pytest.raises(ValueError, match="A15d.4"):
        settled_sum(ETA_GW150914, v, 2)


def test_a_truncated_result_carries_the_size_of_its_first_omitted_term_as_its_model_error():
    """Model error: the series to order k carries |term k+1| as a fraction of the leading order; at 3.5PN, the
    last term's size. The leading order carries |1PN term|. Each is a standard uncertainty, beside the range."""
    v = _gw150914_speed(35.0)
    rows = partial_sums(ETA_GW150914, v)
    assert rows[0].model_error == pytest.approx(abs(rows[1].value - 1.0), rel=1e-12)
    assert rows[1].model_error == pytest.approx(abs(rows[2].value - rows[1].value), rel=1e-12)
    assert rows[-1].model_error == pytest.approx(abs(rows[-1].value - rows[-2].value), rel=1e-12)


def test_the_leading_order_model_error_at_35_hz_is_0_072_s_and_the_combination_is_in_quadrature():
    """The leading order's τ(35 Hz) is 0.165 s with a model error of 0.072 s (the 1PN term, +0.44), and the
    combined standard uncertainty with the masses' 0.016 s is about 0.074 s."""
    mass = detector_chirp_mass()
    f = Quantity(35.0, HERTZ)
    sigma_model = leading_model_sigma(mass, f)
    assert sigma_model.value == pytest.approx(0.072, abs=0.001)
    tau = time_to_coalescence(mass, f, bound=BREAKDOWN_V_OVER_C)
    combined = combined_uncertainty(tau, sigma_model)
    measured = tau.radius / SIGMAS
    assert combined.radius / SIGMAS == pytest.approx(math.hypot(measured, sigma_model.value), rel=1e-12)


def test_the_series_refuses_a_mass_ratio_outside_the_symmetric_range_and_a_non_positive_speed():
    """A15d.4: 0 < η ≤ 1/4 (the symmetric mass ratio, the equal-mass limit at 1/4), and v > 0."""
    with pytest.raises(ValueError, match="A15d.4"):
        partial_sums(0.3, 0.1)
    with pytest.raises(ValueError, match="A15d.4"):
        partial_sums(0.0, 0.1)
    with pytest.raises(ValueError, match="A15d.4"):
        partial_sums(0.2, 0.0)


def test_the_series_to_3_5pn_at_gw150914_s_35_hz_is_reported_as_a_series_with_its_breakdown_flagged():
    """The series at 35 Hz gives a τ for 3.5PN, but its breakdown is flagged: τ and its model error both shown."""
    mass = detector_chirp_mass()
    f = Quantity(35.0, HERTZ)
    with pytest.raises(ValueError, match="A15d.4"):
        time_to_coalescence_series(mass, ETA_GW150914, f, 3.5)
    tau, sigma = time_to_coalescence_series(mass, ETA_GW150914, f, 1)
    assert tau.value == pytest.approx(0.237, abs=0.001)
    assert sigma.value == pytest.approx(0.127, abs=0.002)  # |1.5PN term| × τ_leading


def test_the_chirp_mass_and_the_mass_ratio_fix_the_total_mass_and_so_v_over_c():
    """v/c = (π T_⊙ M f)^(1/3) with M = 𝓜 η^(-3/5); at equal masses this is the leading order's speed."""
    from engine.tier15d_waves.chirp import velocity_over_c

    f = Quantity(35.0, HERTZ)
    assert velocity_over_c_pn(30.6, EQUAL_MASS_ETA, f) == pytest.approx(velocity_over_c(30.6, 35.0), rel=1e-12)
    assert velocity_over_c_pn(30.6, ETA_GW150914, f) == pytest.approx(0.337, abs=0.001)


def test_the_gw150914_mass_ratio_is_the_symmetric_one_of_the_central_masses():
    """η = m_1 m_2 / (m_1 + m_2)², scale-free, so the detector and source frames give the same value."""
    m1, m2 = detector_masses()
    assert m1 * m2 / (m1 + m2) ** 2 == pytest.approx(ETA_GW150914, rel=1e-12)


def _gw150914_speed(frequency):
    """v/c for GW150914's detector-frame chirp mass and η at a gravitational-wave frequency (Hz)."""
    return velocity_over_c_pn(detector_chirp_mass().value, ETA_GW150914, Quantity(frequency, HERTZ))
