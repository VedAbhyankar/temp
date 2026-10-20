"""Tier 15d's 1PN frequency track and waveform (slice 23, docs/plans/phase_a_rest.md, 15d.2).

Trigger (Tier 15d, slice 23): the chirp of test_tier15d_chirp.py is the leading (quadrupole) order alone, and its model
error is not carried. At GW150914's 35 Hz the 1PN term of the frequency derivative is about a third of the leading term
and the 1.5PN tail term is about half of it, so the leading sweep is not a usable prediction there, and nothing in Tier 15d
states that. The gate audit (docs/rigor/tier15d_audit.md, section 3, item 2) asks for both terms and their sizes.

The coefficients, read from Blanchet's review (arXiv:1310.1528, the energy flux paragraph "At long last, adding all
pieces together"): F = (32/5) ν² x⁵ [1 + (−1247/336 − 35ν/12) x + 4π x^(3/2)], and the binding energy of Sect. 3.2.5.
With dx/dt = −F / (dE/dx) the frequency derivative is df/dt = leading × [1 − (743/336 + 11η/4) x + 4π x^(3/2)].
"""

import math

import pytest

from engine.tier15d_waves.chirp import T_SUN
from engine.tier15d_waves.chirp import TAIL_COEFFICIENT as TAU_TAIL_COEFFICIENT

from engine.tier15d_waves.waveform import (
    X_BOUND,
    frequency_coefficient_1pn,
    pn_terms,
    refusal_frequency,
    strain_track,
    sweep_rate,
    tau_series_coefficients,
)
from simulation.datasets.gw150914 import detector_masses


def _total_and_eta(m1, m2):
    total = m1 + m2
    return total, m1 * m2 / total**2


def test_the_1pn_term_of_the_sweep_at_35_hz_is_carried_as_a_model_error():
    """At 35 Hz, GW150914's x is about 0.114; the 1PN term of df/dt is −(743/336 + 11η/4) x, about −0.33 of the leading
    sweep. The leading sweep alone (A15d.3) omits it, so its model error is the size of this term."""
    m1, m2 = detector_masses()
    total, eta = _total_and_eta(m1, m2)
    x = (math.pi * (T_SUN) * total * 35.0) ** (2.0 / 3.0)
    one_pn, tail = pn_terms(m1, m2, 35.0)
    assert one_pn == pytest.approx(-(743.0 / 336.0 + 11.0 * eta / 4.0) * x, rel=1e-12)
    assert -0.36 < one_pn < -0.30
    assert 0.45 < tail < 0.52
    assert T_SUN > 0.0


def test_the_1pn_correction_is_the_coefficient_of_the_frequency_series_times_x():
    """The coefficient 743/336 + 11η/4 is the one of the frequency series, at GW150914's η = 0.2471."""
    m1, m2 = detector_masses()
    _, eta = _total_and_eta(m1, m2)
    assert frequency_coefficient_1pn(eta) == pytest.approx(743.0 / 336.0 + 11.0 * eta / 4.0, rel=1e-15)
    assert frequency_coefficient_1pn(0.25) == pytest.approx(743.0 / 336.0 + 11.0 / 16.0, rel=1e-15)


def test_the_frequency_series_integrates_to_the_time_series_of_the_chirp_module():
    """Integrating dt/dx of the frequency series from x to infinity gives the time-to-coalescence series of chirp.py:
    the 1PN coefficient 4/3 times the frequency one, and the tail −(8π/5) × 4 = −32π/5. Checked as the same numbers."""
    one_pn, tail = tau_series_coefficients(0.25)
    assert one_pn == pytest.approx(743.0 / 252.0 + 11.0 * 0.25 / 3.0, rel=1e-15)
    assert tail == pytest.approx(TAU_TAIL_COEFFICIENT, rel=1e-15)


def test_the_sweep_is_refused_above_x_of_0p2_at_gw150914_s_masses():
    """The waveform's bound is x = 0.2 (X_BOUND, the owner's value in the slice, with no source yet): GW150914's sweep is
    refused above the frequency where x reaches it, about 81.6 Hz, and admitted below it."""
    m1, m2 = detector_masses()
    total, _ = _total_and_eta(m1, m2)
    f_refuse = refusal_frequency(m1, m2)
    assert f_refuse == pytest.approx(X_BOUND**1.5 / (math.pi * T_SUN * total), rel=1e-12)
    assert 81.0 < f_refuse < 82.0
    assert sweep_rate(m1, m2, f_refuse * 0.99) > 0.0
    with pytest.raises(ValueError):
        sweep_rate(m1, m2, f_refuse * 1.01)


def test_a_track_starting_above_its_refusal_frequency_is_refused():
    """The strain track of the leading amplitude is refused for a start at 150 Hz (x about 0.30 at GW150914)."""
    m1, m2 = detector_masses()
    with pytest.raises(ValueError):
        strain_track(m1, m2, 150.0, 0.01, 1e-5)
