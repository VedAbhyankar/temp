"""The trigger to leave Tier 15b, in Tier 15b's vocabulary: a light ray grazing the Sun, treated as a
massive particle at speed c (Soldner 1801: 2GM/(c^2 b) = 0.876 arcseconds at b = R_sun, the Newtonian
value), against the measured deflection.

The measurements (simulation/datasets/light_deflection.py): Dyson, Eddington and Davidson (Phil. Trans.
R. Soc. A 220, 291, 1920, DOI 10.1098/rsta.1920.0009): Sobral 1.98 ± 0.12 arcseconds, Príncipe 1.61 ±
0.30. The VLBI value of γ, 0.99983 ± 0.00045 (Lambert and Le Poncin-Lafitte, A&A 499, 331, 2009, DOI
10.1051/0004-6361/200911714; the number as the owner's brief gives it, not yet read in the paper's text),
gives the deflection (1 + γ)/2 × 1.7505 arcseconds.

Soldner's value disagrees with VLBI and with Sobral beyond 5σ. The general-relativistic null orbit of
Tier 15c agrees with each within 3σ: the trigger is passed when the run's deflection is that value."""

import math

from engine.tier5_gravitation.units import SUN_GM

ARCSECONDS_PER_RADIAN = 206264.80624709636
R_SUN = 6.957e8  # metres, IAU 2015 nominal (Prsa et al. 2016)
C = 299792458.0  # m/s, exact
GM_SUN = float(SUN_GM.value)
VLBI_GAMMA, VLBI_GAMMA_SIGMA = 0.99983, 0.00045
VLBI_GR, VLBI_GR_SIGMA = (1.0 + VLBI_GAMMA) / 2.0 * 1.7505, VLBI_GAMMA_SIGMA / 2.0 * 1.7505
SOBRAL, SOBRAL_SIGMA = 1.98, 0.12  # Dyson, Eddington and Davidson (1920)
PRINCIPE, PRINCIPE_SIGMA = 1.61, 0.30


def _sigma(a, sigma_a, b, sigma_b):
    """Standard uncertainties of a difference, combined in quadrature (A0.40)."""
    return (a - b) / math.sqrt(sigma_a * sigma_a + sigma_b * sigma_b)


def test_a_light_ray_grazing_the_sun_bends_by_the_gr_value_and_not_by_soldners():
    """Soldner's Newtonian 0.876″ is beyond 5σ from VLBI and from Sobral; the null orbit's deflection
    from the run agrees with VLBI, Sobral and Príncipe within 3σ."""
    from engine.tier15c_light import deflection

    soldner = deflection.soldner_deflection(GM_SUN, R_SUN, C) * ARCSECONDS_PER_RADIAN
    gr, _ = deflection.null_deflection(GM_SUN, R_SUN, c=C)
    gr = gr * ARCSECONDS_PER_RADIAN
    assert abs(_sigma(soldner, 0.0, VLBI_GR, VLBI_GR_SIGMA)) > 5.0  # A0.40: disagrees beyond 5σ
    assert abs(_sigma(soldner, 0.0, SOBRAL, SOBRAL_SIGMA)) > 5.0
    assert abs(_sigma(gr, 0.0, VLBI_GR, VLBI_GR_SIGMA)) < 3.0  # A0.40: agrees within 3σ
    assert abs(_sigma(gr, 0.0, SOBRAL, SOBRAL_SIGMA)) < 3.0
    assert abs(_sigma(gr, 0.0, PRINCIPE, PRINCIPE_SIGMA)) < 3.0
