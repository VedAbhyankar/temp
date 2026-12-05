"""Tier 15d's 1PN frequency track and waveform (slice 23, docs/project/plans/archive/phase_a_rest.md, 15d.2), sprint 2.

Trigger (Tier 15d, slice 23): the chirp of test_tier15d_chirp.py is the leading (quadrupole) order alone, and its model
error is not carried. At GW150914's 35 Hz the 1PN term of the frequency derivative is about a third of the leading term
and the 1.5PN tail about half of it. The limits follow A15d.3's own criterion: each omitted term at most 10 % of the
kept terms, on the time to coalescence. The coefficients are from Blanchet's review (arXiv:1310.1528): the energy flux
(paragraph "At long last, adding all pieces together") and the circular-orbit energy after eq. (373), Sect. 3.2.5.
"""

import math
from fractions import Fraction

import pytest

from physics.relativity.general.chirp import MAX_FIRST_CORRECTION, T_SUN
from physics.relativity.general.chirp import TAIL_COEFFICIENT as TAU_TAIL_COEFFICIENT
from physics.relativity.general.waveform import (
    X_BOUND,
    frequency_coefficient_1pn,
    frequency_of_x,
    order_limit_frequency,
    pn_terms,
    refusal_frequency,
    strain_track,
    sweep_rate,
    symmetric_mass_ratio,
    tau_series_coefficients,
    x_of_frequency,
)
from simulation.datasets.gw150914 import detector_masses


def _total_and_eta(m1, m2):
    total = m1 + m2
    return total, m1 * m2 / total**2


def test_the_1pn_term_of_the_sweep_at_35_hz_is_carried_as_a_model_error():
    """At 35 Hz, GW150914's x is about 0.114; the 1PN term of df/dt is −(743/336 + 11η/4) x, about −0.33 of the
    leading sweep, and the 1.5PN tail +4π x^(3/2) is about +0.48."""
    m1, m2 = detector_masses()
    total, eta = _total_and_eta(m1, m2)
    x = (math.pi * T_SUN * total * 35.0) ** (2.0 / 3.0)
    one_pn, tail = pn_terms(m1, m2, 35.0)
    assert one_pn == pytest.approx(-(743.0 / 336.0 + 11.0 * eta / 4.0) * x, rel=1e-12)
    assert -0.36 < one_pn < -0.30
    assert 0.45 < tail < 0.52


def test_the_1pn_correction_is_the_coefficient_of_the_frequency_series_times_x():
    """The coefficient 743/336 + 11η/4 is the one of the frequency series, at GW150914's η = 0.2471."""
    m1, m2 = detector_masses()
    _, eta = _total_and_eta(m1, m2)
    assert frequency_coefficient_1pn(eta) == pytest.approx(743.0 / 336.0 + 11.0 * eta / 4.0, rel=1e-15)
    assert frequency_coefficient_1pn(0.25) == pytest.approx(743.0 / 336.0 + 11.0 / 16.0, rel=1e-15)


def test_the_frequency_series_integrates_to_the_time_series_of_the_chirp_module():
    """Integrating dt/dx of the frequency series from x to infinity gives the time-to-coalescence series of chirp.py:
    the 1PN coefficient 4/3 times the frequency one, and the tail −(8π/5) × 4 = −32π/5."""
    one_pn, tail = tau_series_coefficients(0.25)
    assert one_pn == pytest.approx(743.0 / 252.0 + 11.0 * 0.25 / 3.0, rel=1e-15)
    assert tail == pytest.approx(TAU_TAIL_COEFFICIENT, rel=1e-15)


def test_the_flux_and_the_circular_energy_give_the_frequency_coefficients_in_exact_fractions():
    """dx/dt = −F/(dE/dx) with F = (32/5)ν² x⁵ [1 + f₁ x + ...] and E = −(μx/2)[1 + e₁ x + ...]: the relative
    coefficient is f₁ − 2e₁. With f₁ = −1247/336 − 35ν/12 (flux) and e₁ = −3/4 − ν/12 (energy), it must be
    −743/336 − 11ν/4, the coefficient the code uses. Checked as two exact rationals, the constant and the ν term."""
    f1_const, f1_nu = Fraction(-1247, 336), Fraction(-35, 12)
    e1_const, e1_nu = Fraction(-3, 4), Fraction(-1, 12)
    assert f1_const - 2 * e1_const == Fraction(-743, 336)
    assert f1_nu - 2 * e1_nu == Fraction(-11, 4)
    eta = 0.3
    assert frequency_coefficient_1pn(eta) == pytest.approx(
        -float(f1_const - 2 * e1_const) - float(f1_nu - 2 * e1_nu) * eta, rel=1e-15
    )


def test_the_leading_order_holds_to_3p8_hz_for_gw150914_and_is_the_a15d_3_criterion():
    """A15d.3's criterion: the 1PN term of τ at most 10 % at equal masses, so x ≤ 0.1/(743/252 + 11/12) = 0.0259,
    the frequency where x reaches it. For GW150914's total mass that is 3.80 Hz, as chirp.py's refusal gives 3.8 Hz."""
    m1, m2 = detector_masses()
    total, _ = _total_and_eta(m1, m2)
    assert X_BOUND == pytest.approx(MAX_FIRST_CORRECTION / (743.0 / 252.0 + 11.0 / 12.0), rel=1e-15)
    limit = order_limit_frequency(m1, m2, 0)
    assert limit == pytest.approx(frequency_of_x(m1, m2, X_BOUND), rel=1e-15)
    assert limit == pytest.approx(X_BOUND**1.5 / (math.pi * T_SUN * total), rel=1e-12)
    assert 3.79 < limit < 3.80
    assert refusal_frequency(m1, m2) == pytest.approx(limit, rel=1e-15)


def test_the_1pn_order_holds_to_5p09_hz_where_its_omitted_tail_reaches_ten_percent():
    """Order 1's criterion: the omitted 1.5PN tail of τ, (32π/5) x^(3/2), at most 10 % of the 1PN-corrected series,
    1 + (4/3)(743/336 + 11η/4) x, at this binary's η. The limit is the root of that equality."""
    m1, m2 = detector_masses()
    limit = order_limit_frequency(m1, m2, 1)
    x = (math.pi * T_SUN * (m1 + m2) * limit) ** (2.0 / 3.0)
    one, tail = tau_series_coefficients(symmetric_mass_ratio(m1, m2))
    assert abs(tail) * x**1.5 == pytest.approx(MAX_FIRST_CORRECTION * (1.0 + one * x), rel=1e-9)
    assert 5.08 < limit < 5.09
    assert refusal_frequency(m1, m2) < limit


def test_the_sweep_is_refused_above_each_orders_limit():
    """A15d.4: the leading, 1PN and 1.5PN sweeps are refused past their limits; the 1.5PN order's limit is where the
    series of tau stops decreasing, its tail's size reaching the 1PN term's (docs/guides/data.md), 6.43 Hz for GW150914."""
    m1, m2 = detector_masses()
    for order in (0, 1, 1.5):
        limit = order_limit_frequency(m1, m2, order)
        assert sweep_rate(m1, m2, limit * 0.99, order=order) > 0.0
        with pytest.raises(ValueError):
            sweep_rate(m1, m2, limit * 1.01, order=order)
    one, tail = tau_series_coefficients(symmetric_mass_ratio(m1, m2))
    x = x_of_frequency(m1, m2, order_limit_frequency(m1, m2, 1.5))
    assert abs(tail) * x**1.5 == pytest.approx(one * x, rel=1e-12)  # the two terms' sizes are equal there
    assert 6.4 < order_limit_frequency(m1, m2, 1.5) < 6.45


def test_a_strain_track_from_35_hz_is_refused_at_every_order():
    """GW150914's detected band starts at 35 Hz, above every order's limit (3.80, 5.09 and 6.43 Hz): refused."""
    m1, m2 = detector_masses()
    for order in (0, 1, 1.5):
        with pytest.raises(ValueError):
            strain_track(m1, m2, 35.0, 0.01, 1e-5, order=order)


def test_a_strain_track_below_the_1_5pn_limit_runs_and_starts_at_its_frequency():
    m1, m2 = detector_masses()
    samples = strain_track(m1, m2, 5.0, 0.01, 1e-3, order=1.5)
    assert len(samples) == 11 and samples[0][1] == 5.0


def test_the_gw170817_limits_come_from_its_total_mass_and_the_range_of_its_component_masses():
    """GW170817 (source frame, total 2.74 M⊙ with its component range 1.17 to 1.60 M⊙, both read from the abstract of
    arXiv:1710.05832): the leading limit depends on the total mass only, 98.2 Hz; the 1PN limit depends on η, about
    131.5 Hz for every component pair in the range."""
    total = 2.74
    for m1 in (1.17, 1.37, 1.57):  # m2 = 2.74 - m1 stays in 1.17 to 1.60
        m2 = total - m1
        assert order_limit_frequency(m1, m2, 0) == pytest.approx(98.15, abs=0.05)
        assert 131.4 < order_limit_frequency(m1, m2, 1) < 131.6
    assert x_of_frequency(1.46, 1.28, 98.15) == pytest.approx(X_BOUND, rel=1e-3)


def test_a_track_starting_above_its_refusal_frequency_is_refused():
    """The leading-order strain track is refused for a start above 3.8 Hz (x about 0.30 at 150 Hz at GW150914)."""
    m1, m2 = detector_masses()
    with pytest.raises(ValueError):
        strain_track(m1, m2, 150.0, 0.01, 1e-5, order=0)
