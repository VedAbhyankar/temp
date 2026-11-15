"""The trigger to leave Tier 15b, in Tier 15b's vocabulary: a light ray grazing the Sun, treated as a
massive particle at speed c (Soldner 1801: 2GM/(c^2 b) = 0.876 arcseconds at b = R_sun, the Newtonian
value), against the measured deflection.

The measurements (simulation/datasets/light_deflection.py): Dyson, Eddington and Davidson (Phil. Trans.
R. Soc. A 220, 291, 1920, DOI 10.1098/rsta.1920.0009): Sobral 1.98 ± 0.12 arcseconds, Príncipe 1.61 ±
0.30. The VLBI value of γ, 0.99983 ± 0.00045 (Shapiro, Davis, Lebach and Gregory, Phys. Rev. Lett. 92, 121101,
2004, DOI 10.1103/PhysRevLett.92.121101; the abstract's "estimated standard error", the paper's text not read).
VLBI measures γ, so the run's γ, (2(δ − δ₂)/δ₁ − 1, with δ₁ and δ₂ the first- and second-order terms at
the same radius), goes beside it; Soldner's value is γ = 0.

Soldner's value disagrees with VLBI and with Sobral beyond 5σ. The general-relativistic null orbit of
Tier 15c agrees with each within 3σ: the trigger is passed when the run's deflection is that value."""

import math

from physics.gravitation.units import SUN_GM

ARCSECONDS_PER_RADIAN = 206264.80624709636
R_SUN = 6.957e8  # metres, IAU 2015 nominal (Prsa et al. 2016)
C = 299792458.0  # m/s, exact
GM_SUN = float(SUN_GM.value)
VLBI_GAMMA, VLBI_GAMMA_SIGMA = 0.99983, 0.00045
SOBRAL, SOBRAL_SIGMA = 1.98, 0.12  # Dyson, Eddington and Davidson (1920)
PRINCIPE, PRINCIPE_SIGMA = 1.61, 0.30


def _sigma(a, sigma_a, b, sigma_b):
    """Standard uncertainties of a difference, combined in quadrature (A0.40)."""
    return (a - b) / math.sqrt(sigma_a * sigma_a + sigma_b * sigma_b)


def test_a_light_ray_grazing_the_sun_bends_by_the_gr_value_and_not_by_soldners():
    """Soldner's Newtonian 0.876″ is beyond 5σ from VLBI and from Sobral; the null orbit's deflection
    from the run agrees with VLBI, Sobral and Príncipe within 3σ."""
    from physics.relativity.general import deflection

    soldner = deflection.soldner_deflection(GM_SUN, R_SUN, C) * ARCSECONDS_PER_RADIAN
    gr, _ = deflection.null_deflection(GM_SUN, R_SUN, c=C)
    gr = gr * ARCSECONDS_PER_RADIAN
    gamma_soldner = deflection.ppn_gamma(soldner / ARCSECONDS_PER_RADIAN, GM_SUN, R_SUN, C)
    gamma_run = deflection.ppn_gamma(gr / ARCSECONDS_PER_RADIAN, GM_SUN, R_SUN, C)
    assert abs(_sigma(gamma_soldner, 0.0, VLBI_GAMMA, VLBI_GAMMA_SIGMA)) > 5.0  # A0.40: beyond 5σ
    assert abs(_sigma(soldner, 0.0, SOBRAL, SOBRAL_SIGMA)) > 5.0
    assert abs(_sigma(gamma_run, 0.0, VLBI_GAMMA, VLBI_GAMMA_SIGMA)) < 3.0  # A0.40: within 3σ
    assert abs(_sigma(gr, 0.0, SOBRAL, SOBRAL_SIGMA)) < 3.0
    assert abs(_sigma(gr, 0.0, PRINCIPE, PRINCIPE_SIGMA)) < 3.0


def test_the_run_is_the_first_and_second_order_terms_and_its_error_is_declared():
    """The run against the expansion 4GM/(c² b) + (15π/4)(GM/(c² b))², at b = R_sun: they agree to 1e-6
    arcseconds, the third-order term being of order 1e-10 arcseconds; the step-doubling estimate (A15b.4)
    is below 1e-7 arcseconds. The run's γ is 1 to 1e-6."""
    from physics.relativity.general import deflection

    run, estimate = deflection.null_deflection(GM_SUN, R_SUN, c=C)
    series = deflection.first_order_deflection(GM_SUN, R_SUN, C) + deflection.second_order_term(GM_SUN, R_SUN, C)
    assert abs(run - series) * ARCSECONDS_PER_RADIAN < 1e-6
    assert abs(estimate) * ARCSECONDS_PER_RADIAN < 1e-7  # A15b.4: the estimate, labelled as such
    assert abs(deflection.ppn_gamma(run, GM_SUN, R_SUN, C) - 1.0) < 1e-6
    assert deflection.ppn_gamma(deflection.soldner_deflection(GM_SUN, R_SUN, C), GM_SUN, R_SUN, C) < 0.0  # 0 less δ₂'s share
