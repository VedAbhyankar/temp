"""Tier 15d's chirp: the leading-order frequency sweep of a circular inspiral, checked against GW150914.

Trigger (Tier 15d, slice 2): GW150914's signal rises from 35 to 150 Hz in about 0.2 s (Abbott et al., PRL 116,
061102, 2016, the paragraph after Fig. 1). Its frequency and frequency derivative fix a chirp mass, and the
quadrupole formulas must recover that chirp mass and the time the signal takes to leave 35 Hz.

The paper's figures: the masses are in Table I, in the source frame, as medians with 90% credible intervals,
36 (+5, -4) and 29 (+4, -4) solar masses, the redshift 0.09 (+0.03, -0.04). The detector frame is (1 + z) times the
source frame. The paper's own detector-frame chirp mass is "M ≃ 30 M⊙" in the same paragraph, with no interval.
A 90% half-width is taken as Z90 standard uncertainties (a Gaussian's two-sided 90% quantile), each input
independent: the paper prints no covariance.

Leading order only: A15d.3 admits the sweep while its first post-Newtonian correction to τ is at most 10 %
(v/c ≤ MAX_V_OVER_C = 0.161), and a caller may widen the bound up to BREAKDOWN_V_OVER_C = 0.509, where that
correction equals the leading term. GW150914 at 35 Hz (v/c about 0.34) lies between the two.
"""

import math

import pytest

from engine.tier0_kinematics_scalar.quantity import DIMENSIONLESS, Quantity
from engine.tier5_gravitation.units import SIGMAS
from engine.tier15d_waves.chirp import (
    BREAKDOWN_V_OVER_C,
    HERTZ,
    MAX_FIRST_CORRECTION,
    MAX_V_OVER_C,
    first_corrections,
    chirp_mass_from_sweep,
    frequency_derivative,
    time_to_coalescence,
    velocity_over_c,
)
from engine.tier15d_waves.inspiral import chirp_mass

Z90 = 1.6449  # the two-sided 90% quantile of a Gaussian, in standard uncertainties


def _gw150914_detector_chirp():
    """(𝓜_det, σ) in solar masses: 𝓜_det = (1 + z) 𝓜(36, 29), each input's standard uncertainty its 90%
    half-width over Z90, the propagation first order in quadrature (its partials are the log slopes)."""
    m1, m2, z = 36.0, 29.0, 0.09
    s1 = (5.0 + 4.0) / 2.0 / Z90
    s2 = (4.0 + 4.0) / 2.0 / Z90
    sz = (0.03 + 0.04) / 2.0 / Z90
    total = m1 + m2
    d1 = 0.6 / m1 - 0.2 / total  # ∂ ln 𝓜 / ∂ m1, from 𝓜 = (m1 m2)^(3/5) / (m1 + m2)^(1/5)
    d2 = 0.6 / m2 - 0.2 / total
    value = (1.0 + z) * chirp_mass(m1, m2)
    relative = math.sqrt((d1 * s1) ** 2 + (d2 * s2) ** 2 + (sz / (1.0 + z)) ** 2)
    return value, value * relative


def _gw150914_chirp_quantity():
    """The detector-frame chirp mass as a Quantity whose range is SIGMAS standard uncertainties."""
    value, sigma = _gw150914_detector_chirp()
    return Quantity(value, DIMENSIONLESS, radius=SIGMAS * sigma)


def test_the_chirp_mass_round_trips_through_the_frequency_sweep():
    """Choose 𝓜, compute f and ḟ at 35 Hz from the sweep, recover 𝓜 from them: 1e-12 relative."""
    for mass in (1.2, 28.1, 30.6):
        f = Quantity(35.0, HERTZ)
        sweep = frequency_derivative(Quantity(mass, DIMENSIONLESS), f, bound=BREAKDOWN_V_OVER_C)
        recovered = chirp_mass_from_sweep(f, sweep)
        assert abs(recovered.value - mass) <= 1e-12 * mass


def test_the_time_to_coalescence_is_the_integral_of_the_inverse_sweep():
    """τ(f) = ∫_f^F df'/ḟ(f') + τ(F). The closed form from 35 Hz less the closed form from a cutoff F equals
    the integral from 35 Hz to F, taken by Simpson's rule in ln f (2e4 panels), within 1e-9 relative. F = 100 Hz
    keeps every panel inside A15d.3's widest bound (v/c about 0.48 at 100 Hz)."""
    mass = Quantity(30.6, DIMENSIONLESS)
    low, cutoff = 35.0, 100.0
    n = 20000
    u0, u1 = math.log(low), math.log(cutoff)
    h = (u1 - u0) / n
    total = 0.0
    for k in range(n + 1):
        f = math.exp(u0 + k * h)
        integrand = f / frequency_derivative(mass, Quantity(f, HERTZ), BREAKDOWN_V_OVER_C).value  # df = f du
        weight = 1.0 if k in (0, n) else (4.0 if k % 2 else 2.0)
        total += weight * integrand
    numeric = total * h / 3.0
    closed = time_to_coalescence(mass, Quantity(low, HERTZ), BREAKDOWN_V_OVER_C).value - time_to_coalescence(
        mass, Quantity(cutoff, HERTZ), BREAKDOWN_V_OVER_C
    ).value
    assert abs(numeric - closed) <= 1e-9 * closed


def test_the_time_from_35_hz_for_gw150914_is_leading_order_outside_its_controlled_range():
    """Leading order from 35 Hz with the detector-frame chirp mass: τ = 0.165 s with a standard uncertainty of
    about 0.016 s from the masses' intervals. The default bound refuses it (A15d.3): the 1PN term is +0.44 of
    the leading term and the 1.5PN term −0.77, so the range holds the inputs' uncertainty and not the
    truncation, and no σ comparison with the printed 0.2 s is made."""
    mass = _gw150914_chirp_quantity()
    with pytest.raises(ValueError):
        time_to_coalescence(mass, Quantity(35.0, HERTZ))
    tau = time_to_coalescence(mass, Quantity(35.0, HERTZ), bound=BREAKDOWN_V_OVER_C)
    assert abs(tau.value - 0.165) < 0.001
    assert abs(tau.radius / SIGMAS - 0.0165) < 0.001  # (5/3) of the mass's 6% relative standard uncertainty
    one_pn, tail = first_corrections(mass.value, 35.0)
    assert abs(one_pn - 0.438) < 0.001 and abs(tail + 0.766) < 0.001


def test_the_time_range_is_the_chirp_mass_interval_carried_by_the_five_thirds_power():
    """τ ∝ 𝓜^(-5/3): the relative range of τ is (5/3) times the relative range of 𝓜 (first order)."""
    value, sigma = _gw150914_detector_chirp()
    tau = time_to_coalescence(_gw150914_chirp_quantity(), Quantity(35.0, HERTZ), BREAKDOWN_V_OVER_C)
    assert tau.radius / SIGMAS / tau.value == pytest.approx((5.0 / 3.0) * sigma / value, rel=1e-9)


def test_the_detector_frame_chirp_mass_is_one_plus_z_times_the_source_frame_and_the_paper_s_30():
    """The source-frame chirp mass of 36 and 29 solar masses is 28.1; with z = 0.09 the detector frame is
    30.6, within 3σ of the paper's printed 30 solar masses."""
    value, sigma = _gw150914_detector_chirp()
    assert chirp_mass(36.0, 29.0) == pytest.approx(28.1, abs=0.05)
    assert value == pytest.approx(30.6, abs=0.05)
    assert abs(value - 30.0) < SIGMAS * sigma


def test_the_sweep_is_refused_above_its_velocity_bound():
    """A15d.3: the bound is where the 1PN term of τ reaches 10 % of the leading term at equal masses. At 3 Hz
    GW150914 is admitted; at 35 Hz (v/c about 0.34) it is refused unless the caller widens the bound; at 150 Hz
    (v/c about 0.55) it is refused under every bound, and no bound above BREAKDOWN_V_OVER_C is accepted."""
    mass = Quantity(30.6, DIMENSIONLESS)
    v = MAX_V_OVER_C
    assert math.isclose(first_corrections(30.6, (v / velocity_over_c(30.6, 1.0)) ** 3)[0], MAX_FIRST_CORRECTION)
    frequency_derivative(mass, Quantity(3.0, HERTZ))
    assert MAX_V_OVER_C < velocity_over_c(30.6, 35.0) < BREAKDOWN_V_OVER_C < velocity_over_c(30.6, 150.0)
    with pytest.raises(ValueError):
        frequency_derivative(mass, Quantity(35.0, HERTZ))
    frequency_derivative(mass, Quantity(35.0, HERTZ), bound=BREAKDOWN_V_OVER_C)
    with pytest.raises(ValueError):
        frequency_derivative(mass, Quantity(150.0, HERTZ), bound=BREAKDOWN_V_OVER_C)
    with pytest.raises(ValueError):
        time_to_coalescence(mass, Quantity(35.0, HERTZ), bound=0.6)


def test_a_non_positive_chirp_mass_or_frequency_is_refused():
    """The sweep needs a positive chirp mass and a positive frequency (A15d.3's domain)."""
    with pytest.raises(ValueError):
        frequency_derivative(Quantity(0.0, DIMENSIONLESS), Quantity(35.0, HERTZ))
    with pytest.raises(ValueError):
        time_to_coalescence(Quantity(30.0, DIMENSIONLESS), Quantity(-1.0, HERTZ))
