"""Tycho's oppositions of Mars: the systematic Tycho's Sun puts into them, and the ellipse set
against the equant by the residuals' pattern (simulation/datasets/tycho.py, DATA.md rule 3)."""

import math

from simulation.datasets import tycho

ARCMIN = math.pi / (180.0 * 60.0)


def test_tychos_solar_eccentricity_explains_the_sine_in_the_places():
    raw = tycho.shape_test()
    corrected = tycho.shape_test(corrected=True)
    assert abs(raw["rms ellipse"] / ARCMIN - 3.24) < 0.005
    assert abs(corrected["rms ellipse"] / ARCMIN - 1.41) < 0.005
    errors = [tycho.solar_error(row) / ARCMIN for row in tycho.OPPOSITIONS]
    assert abs(errors[6] + 4.32) < 0.005 and abs(errors[10] - 4.32) < 0.005


def test_the_pattern_rejects_the_equant_where_one_place_cannot():
    raw = tycho.shape_test()
    assert abs(raw["F"] - 2.51) < 0.005 and abs(raw["p F"] - 0.062) < 0.0005
    assert abs(raw["lambda"] - 0.17) < 0.005 and abs(raw["t equant"] - 4.32) < 0.005
    corrected = tycho.shape_test(corrected=True)
    assert corrected["t ellipse"] < 3.0 < 5.0 < corrected["t equant"]


def test_the_distributions_match_their_tables():
    assert abs(tycho._t_two_sided(2.228, 10) - 0.05) < 1e-4  # t(10), two-sided 5%
    assert abs(tycho._f_upper(2.69, 12, 12) - 0.05) < 1e-3  # F(12, 12), upper 5%
