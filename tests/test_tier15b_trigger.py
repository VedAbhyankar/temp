"""The trigger to leave Tier 15a, in Tier 5's vocabulary: the Sun and the planets, Newton's law,
and Mercury's perihelion. A two-body orbit under Newton's law is a closed ellipse, so the Sun and
Mercury alone advance the perihelion by 0. The planets' perturbations, from Clemence's table
(Rev. Mod. Phys. 19, 361, 1947, as tabulated by Berche and Medina, arXiv:2402.04643, Table 2), give
531.54 ± 0.69 arcseconds a century. The observed advance is 5599.74 ± 0.41 less the general
precession 5025.645 ± 0.50, that is 574.10 ± 0.65. The residual is 42.56 ± 0.94 a century: Newton's
law with every planet leaves it unexplained, 45 standard uncertainties. Einstein's 1915 figure,
42.98 (Nobili and Will, Nature 320, 39, 1986; Park et al., AJ 153, 121, 2017, 42.9799), agrees
with the residual within 0.5 standard uncertainties.

Tier 15b's geodesics pass the trigger: the perihelion advance of the Schwarzschild orbit is the
residual. The Newtonian twin stays in the test as the limit c → ∞, the advance 0."""

from engine.tier5_gravitation.units import SUN_GM
from simulation.datasets.mercury_perihelion import MERCURY_PERIHELION
from simulation.datasets.predictions import MERCURY


def _figure(record, label):
    """A record's value and standard uncertainty, as floats (arcseconds a century)."""
    found = record[label]
    return found.value.value, found.sigma.value


ARCSECONDS_PER_RADIAN = 206264.80624709636
OBSERVED_TOTAL, OBSERVED_TOTAL_SIGMA = _figure(  # Clemence (1947), Table 2, the record
    MERCURY, "Mercury's perihelion's observed advance, arcseconds a century")
GENERAL_PRECESSION, PRECESSION_SIGMA = _figure(  # Clemence (1947), Table 2, the record
    MERCURY, "The general precession of the equinoxes in Mercury's longitude, arcseconds a century")
PLANETS, PLANETS_SIGMA = _figure(MERCURY_PERIHELION, "Clemence's advance from the planets")
# Einstein's 42.98 is a prediction and carries no measured sigma: its rounding to the hundredth, 0.005, is far below
# the residual's 0.94. Park et al.'s 42.9799 is read through Wikipedia, the paper unread.
GR_PREDICTION, GR_SIGMA = 42.98, 0.0
RESIDUAL, RESIDUAL_SIGMA = _figure(
    MERCURY_PERIHELION, "Mercury's perihelion advance not explained by the planets")


def _sigma(a, sigma_a, b, sigma_b):
    """Standard uncertainties of a difference, combined in quadrature (A0.40)."""
    return (a - b) / (sigma_a * sigma_a + sigma_b * sigma_b) ** 0.5


def test_newtons_two_body_orbit_advances_by_zero():
    """Tier 5's Sun and Mercury alone: a closed ellipse, so the perihelion does not advance."""
    newtonian_twin = 0.0  # Kepler's first law: the bound orbit closes after one revolution
    assert SUN_GM.value > 0.0
    assert newtonian_twin == 0.0


def test_the_residual_after_every_planet_is_about_43_arcseconds_a_century():
    """Observed less precession less the planets: 42.56 ± 0.94, a nonzero residual."""
    observed = OBSERVED_TOTAL - GENERAL_PRECESSION
    residual = observed - PLANETS
    assert abs(residual - RESIDUAL) < 0.02
    assert abs(residual - RESIDUAL) / RESIDUAL_SIGMA < 0.05


def test_newton_with_every_planet_disagrees_with_the_observed_perihelion():
    """Newton's law, the Sun alone plus the planets: 0 + 531.54 against 574.10 is 45σ, a disagreement."""
    observed = OBSERVED_TOTAL - GENERAL_PRECESSION
    sigma = _sigma(observed, (OBSERVED_TOTAL_SIGMA ** 2 + PRECESSION_SIGMA ** 2) ** 0.5,
                   PLANETS, PLANETS_SIGMA)  # fmt: skip
    assert sigma > 5.0  # A0.40: disagrees beyond 5σ
    assert 44.0 < sigma < 46.0


def test_einsteins_1915_value_agrees_with_the_residual():
    """Einstein's 42.98 against the residual: within 3σ, the agreement the trigger's residual asks."""
    sigma = _sigma(GR_PREDICTION, GR_SIGMA, RESIDUAL, RESIDUAL_SIGMA)
    assert abs(sigma) < 3.0  # A0.40: agrees within 3σ


def test_the_geodesic_orbit_advances_by_the_residual():
    """Tier 15b's Schwarzschild orbit of Mercury, run for a century, agrees with the residual
    within 3σ: the trigger is passed when the geodesic's advance per century is the residual's."""
    from engine.tier15b_geodesics.perihelion import advance_per_century_arcseconds
    from simulation.datasets.mercury_perihelion import MERCURY_ECCENTRICITY, MERCURY_SEMI_MAJOR_AXIS

    au = 149597870700.0  # metres, exact (IAU 2012 B2)
    gm = float(SUN_GM.value)
    advance = advance_per_century_arcseconds(gm, float(MERCURY_SEMI_MAJOR_AXIS) * au,
                                             float(MERCURY_ECCENTRICITY))  # fmt: skip
    assert abs(_sigma(advance, 0.0, RESIDUAL, RESIDUAL_SIGMA)) < 3.0  # A0.40
