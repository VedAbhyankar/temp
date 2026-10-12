"""Tier 16a's Klein step: a Dirac packet of positive energy on a sharp step of height V0 > E + mc^2
in one space dimension (Klein 1929). The transmitted current is non-zero, and the reflection is
R = ((1 - kappa)/(1 + kappa))^2 (A16a.4). Units hbar = c = m = 1.

For a Schrodinger equation the same step, with E < V0, transmits no current in the steady state.
"""

import math

import pytest

from engine.tier16a_relativistic import klein

GRID = 384  # dx = 0.25: the measured R moves from 0.082 at dx = 0.5 to 0.128 here (predicted 0.147)
LENGTH = 96.0
STEP = LENGTH / 2.0  # the step sits at x = 48, at a grid point
ENERGY = 2.0  # mc^2 units, the kinetic energy mc^2
HEIGHT = 6.0  # V0 = 6: above E + 1 = 3 for the packet's whole energy spread (up to about 2.5)
MOMENTUM = math.sqrt(ENERGY * ENERGY - 1.0)  # p = sqrt(3) in mc units
CENTRE = STEP - 20.0  # the packet starts 20 units left of the step
WIDTH = 3.0  # sigma, in hbar/mc
DT = 0.2
STEPS = 200  # t = 40: both halves of the packet have left the step
TOLERANCE = 0.02  # absolute, on R; the packet is averaged over its energy spread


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


def test_the_measured_reflection_of_a_dirac_packet_matches_the_formula():
    # The packet is positive-energy, so its incident spinor is the projected one. The formula, averaged
    # over the packet's energy spread, is the prediction; the run is the measurement.
    measured_r, measured_t = klein.scatter(GRID, LENGTH, CENTRE, WIDTH, MOMENTUM, STEP, HEIGHT, DT, STEPS)
    predicted = klein.packet_reflection(GRID, LENGTH, CENTRE, WIDTH, MOMENTUM, HEIGHT)
    assert measured_t > 0.5  # the transmitted current is non-zero (Klein 1929)
    assert abs(measured_r - predicted) < TOLERANCE
    assert abs(measured_r + measured_t - 1.0) < 1e-6  # the split step keeps the norm
