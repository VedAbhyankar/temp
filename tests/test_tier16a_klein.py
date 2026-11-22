"""Tier 16a's Klein step: a Dirac packet of positive energy on a sharp step of height V0 > E + mc^2
in one space dimension (Klein 1929). The transmitted current is non-zero, and the reflection is
R = ((1 - kappa)/(1 + kappa))^2 (A16a.4). Units hbar = c = m = 1.

For a Schrodinger equation the same step, with E < V0, transmits no current in the steady state.
"""

import math

import pytest

from physics.quantum.relativistic import klein

COARSE = 384  # dx = 0.25
FINE = 768  # dx = 0.125
LENGTH = 96.0
STEP = LENGTH / 2.0  # the step sits at x = 48, at a grid point
ENERGY = 2.0  # mc^2 units, the kinetic energy mc^2
HEIGHT = 6.0  # V0 = 6: above E + 1 = 3 for the packet's whole energy spread (up to about 2.5)
MOMENTUM = math.sqrt(ENERGY * ENERGY - 1.0)  # p = sqrt(3) in mc units
CENTRE = STEP - 20.0  # the packet starts 20 units left of the step
WIDTH = 3.0  # sigma, in hbar/mc
DT = 0.1  # the splitting error on R: 1.4e-4 at dx = 0.25, 2e-5 at dx = 0.125 (the notes' study)
STEPS = 400  # t = 40: both halves of the packet have left the step
ORDER = 2  # the observed order of the grid error on R: error ratios 3.84, 3.94, 3.97 as dx halves
ESTIMATE = 3e-4  # the study's gap, 2.8e-4, between this pair's extrapolation and R-bar (an estimate)


def test_the_matching_conditions_give_the_closed_form_reflection():
    # kappa^2 = (3 * 5)/(1 * 3) = 5 at E = 2, V0 = 6, so R = ((1 - sqrt5)/(1 + sqrt5))^2 = (7 - 3 sqrt5)/2.
    r, _ = klein.matching(ENERGY, HEIGHT)
    assert math.isclose(klein.kappa(ENERGY, HEIGHT), math.sqrt(5.0), rel_tol=1e-12)
    assert math.isclose(r * r, klein.reflection(ENERGY, HEIGHT), rel_tol=1e-12)
    assert math.isclose(r * r, (7.0 - 3.0 * math.sqrt(5.0)) / 2.0, rel_tol=1e-12)


def test_the_transmitted_current_is_non_zero_and_the_flux_balances():
    # The transmitted wave carries T = 1 - R of the incident flux, positive: the Klein paradox.
    r, _ = klein.matching(ENERGY, HEIGHT)
    transmitted = klein.transmitted_flux_share(ENERGY, HEIGHT)
    assert transmitted > 0.5
    assert math.isclose(r * r + transmitted, 1.0, rel_tol=1e-12)


def test_a_step_below_the_klein_threshold_is_refused():
    # A16a.4: V0 = 2.5 < E + mc^2 = 3 is outside the regime the formula covers.
    with pytest.raises(ValueError, match="A16a.4"):
        klein.reflection(ENERGY, 2.5)


@pytest.mark.slow
def test_the_extrapolated_reflection_of_a_dirac_packet_matches_the_formula():
    # The packet is positive-energy, so its incident spinor is the projected one. The formula, averaged
    # over the packet's energy spread, is the prediction R-bar; the run is the measurement. The sharp
    # step's grid error on R falls as dx^2, so R at dx = 0.25 and 0.125 is extrapolated by Richardson's
    # rule with the observed order, and the extrapolation is checked against R-bar within three times
    # the study's estimate of its error.
    coarse_r, _ = klein.scatter(COARSE, LENGTH, CENTRE, WIDTH, MOMENTUM, STEP, HEIGHT, DT, STEPS)
    fine_r, fine_t = klein.scatter(FINE, LENGTH, CENTRE, WIDTH, MOMENTUM, STEP, HEIGHT, DT, STEPS)
    extrapolated = fine_r + (fine_r - coarse_r) / (2.0**ORDER - 1.0)
    predicted = klein.packet_reflection(FINE, LENGTH, CENTRE, WIDTH, MOMENTUM, HEIGHT)
    assert fine_t > 0.5  # the transmitted current is non-zero (Klein 1929)
    assert abs(fine_r + fine_t - 1.0) < 1e-6  # the split step keeps the norm
    assert abs(extrapolated - predicted) < 3.0 * ESTIMATE
