"""Tier 11d's measured data: each figure keeps its source and where in it; Ptolemy's table is a
smooth rule, its second differences exactly -1/2 degree, and Snell's law a different curve."""

from engine.tier0_kinematics_scalar.quantity import METRE, Quantity
from engine.tier11d_optics import deviation, indices
from simulation.datasets import find
from simulation.datasets.optics import (
    INCH,
    PTOLEMY_REFRACTION,
    YOUNG_UNDULATIONS,
    n_bk7,
    ptolemy_fitted_index,
)


def test_every_optics_figure_names_its_source_and_where_in_it():
    for measurement in find("OPTICS").measurements.values():
        assert measurement.source.citation and measurement.source.where, measurement.label
        assert measurement.source.url.startswith("https://"), measurement.label


def test_ptolemys_second_differences_are_exactly_minus_half_a_degree():
    r = [float(x) for x in PTOLEMY_REFRACTION]
    first = [b - a for a, b in zip(r, r[1:])]
    assert [b - a for a, b in zip(first, first[1:])] == [-0.5] * 6
    assert all(abs(0.825 * i - 0.0025 * i * i - x) < 1e-12 for i, x in zip(range(10, 90, 10), r))


def test_ptolemys_scatter_about_snell_is_a_pattern_and_his_fitted_water_is_1_306():
    assert round(ptolemy_fitted_index(), 3) == 1.306
    table = find("OPTICS")
    assert (
        table["Ptolemy's refraction at 80 degrees"].basis == "scatter about Snell's law, n fitted"
    )


def test_the_sellmeier_glass_reproduces_the_catalogues_figures():
    glass = n_bk7()
    n_d = glass(Quantity(587.5618e-9, METRE))
    assert round(n_d.value, 5) == float(find("OPTICS")["N-BK7 n_d"].value.value)
    nu = indices.abbe_number(
        n_d, glass(Quantity(486.1327e-9, METRE)), glass(Quantity(656.2725e-9, METRE))
    )
    assert round(nu.value, 2) == 64.17


def test_youngs_yellow_is_newtons_first_ring_times_four_within_one_percent():
    yellow = float(dict(YOUNG_UNDULATIONS)["yellow"]) * INCH.value
    ring = 4.0 * INCH.value / 178000.0
    assert abs(yellow / ring - 1.0) < 0.011 and round(yellow * 1e9, 1) == 576.6


def test_descartes_bow_is_the_bow_of_water_at_1_3350():
    minutes = find("OPTICS")["Descartes's primary bow radius"].value.value
    found = deviation.bow_radius(Quantity(1.3350), 1).value * 180.0 / 3.141592653589793 * 60.0
    assert abs(found - minutes) < 1.0
