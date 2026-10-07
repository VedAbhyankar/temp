"""Tier 11d's measured data: each figure keeps its source and where in it; Ptolemy's tables are
smooth rules, their second differences exactly -1/2 degree; Descartes's bow is a computation from
his own index; Brewster's table sums as he says; water and air by their formulations."""

import pytest

from engine.tier0_kinematics_scalar.quantity import METRE, Quantity
from engine.tier11d_optics import deviation, indices
from simulation.datasets import find
from simulation.datasets.optics import (
    BREWSTER_ANGLES,
    INCH,
    N_BK7_INDICES,
    PTOLEMY_GLASS,
    PTOLEMY_REFRACTION,
    SUN_SEMIDIAMETER_MINUTES,
    YOUNG_UNDULATIONS,
    air,
    descartes_index,
    minutes,
    n_bk7,
    ptolemy_fitted_index,
    water,
)

RADIAN_IN_MINUTES = 180.0 / 3.141592653589793 * 60.0


def nm(x):
    return Quantity(x * 1e-9, METRE)


def test_every_optics_figure_names_its_source_and_where_in_it():
    for measurement in find("OPTICS").measurements.values():
        assert measurement.source.citation and measurement.source.where, measurement.label
        assert measurement.source.url.startswith("https://"), measurement.label


@pytest.mark.parametrize("table", [PTOLEMY_REFRACTION, PTOLEMY_GLASS])
def test_ptolemys_second_differences_are_exactly_minus_half_a_degree(table):
    r = [float(x) for x in table]
    first = [b - a for a, b in zip(r, r[1:])]
    assert [b - a for a, b in zip(first, first[1:])] == [-0.5] * 6


def test_ptolemys_water_table_is_a_quadratic_and_its_fitted_index_is_1_306():
    r = [float(x) for x in PTOLEMY_REFRACTION]
    assert all(abs(0.825 * i - 0.0025 * i * i - x) < 1e-12 for i, x in zip(range(10, 90, 10), r))
    assert round(ptolemy_fitted_index(), 3) == 1.306
    reading = find("OPTICS")["Ptolemy's refraction into water at 80 degrees"]
    assert reading.basis == "maximum" and abs(reading.sigma.value - 0.5 / 3**0.5) < 1e-12


def test_the_sellmeier_glass_reproduces_all_twenty_printed_indices():
    glass = n_bk7()
    for wavelength, printed in N_BK7_INDICES:
        assert abs(glass(nm(float(wavelength))).value - float(printed)) < 1.5e-5, wavelength
    nu = indices.abbe_number(glass(nm(587.5618)), glass(nm(486.1327)), glass(nm(656.2725)))
    assert round(nu.value, 2) == 64.17


def test_youngs_yellow_is_newtons_first_ring_times_four_within_one_percent():
    yellow = float(dict(YOUNG_UNDULATIONS)["yellow"]) * INCH.value
    ring = 4.0 * INCH.value / 178000.0
    assert abs(yellow / ring - 1.0) < 0.011 and round(yellow * 1e9, 1) == 576.6
    assert len(YOUNG_UNDULATIONS) == 15


def test_descartes_bows_are_the_bows_of_his_own_index_187_to_250():
    table = find("OPTICS")
    n = descartes_index()
    for k, label in ((1, "greatest angle ONP, primary"), (2, "least angle SQR, secondary")):
        found = deviation.bow_radius(n, k).value * RADIAN_IN_MINUTES
        assert abs(found - table[f"Descartes's {label}"].value.value) < 2.0
    primary = table["Descartes's primary bow radius"].value.value
    assert primary == 41 * 60 + 30 + SUN_SEMIDIAMETER_MINUTES


def test_brewsters_differences_sum_as_he_states_174_minutes_below_and_85_above():
    gaps = [minutes(seen) - minutes(calc) for _, calc, seen in BREWSTER_ANGLES]
    assert -sum(g for g in gaps if g < 0) == 174 and sum(g for g in gaps if g > 0) == 85
    assert len(gaps) == 17


def test_water_against_air_is_the_tabulated_1_3330_and_each_formula_keeps_its_range():
    relative = water("20")(nm(589.3)) / air("20")(nm(589.3))
    assert abs(relative.value - 1.33299) < 1e-5 and relative.radius >= 1.5e-5
    with pytest.raises(ValueError, match="A11.62"):
        water("20")(nm(800.0))
    with pytest.raises(ValueError):
        water("50")
    assert abs(air("20")(nm(633.0)).value - 1.000271) < 2e-6


def test_foucaults_bound_is_a_maximum_and_fizeaus_figure_decides_nothing():
    from simulation.data import compare

    table = find("LIGHT_SPEED")
    foucault = table["Foucault's speed of light in vacuum, 1862"]
    assert foucault.basis == "maximum" and abs(foucault.sigma.value - 500e3 / 3**0.5) < 1e-6
    apparatus = find("LIGHT_SPEED_APPARATUS")
    leagues = apparatus["Fizeau's speed of light, in leagues of 25 to the degree a second"]
    assert leagues.sigma is None
    for measurement in (*table.measurements.values(), *apparatus.measurements.values()):
        assert measurement.source.url.startswith("https://"), measurement.label
    c = Quantity(299792458.0, foucault.value.dimension)
    assert compare("the speed the metre defines", c, foucault).verdict == "disagrees"


def test_the_speeds_are_apart_from_the_apparatus_so_every_row_of_light_speed_is_a_speed():
    from engine.tier0_kinematics_scalar.quantity import METRE_PER_SECOND, SECOND

    for measurement in find("LIGHT_SPEED").measurements.values():
        assert measurement.value.dimension in (METRE_PER_SECOND, SECOND), measurement.label
    apparatus = find("LIGHT_SPEED_APPARATUS")
    assert abs(apparatus["Fizeau's tubes' inner diameter, 1851"].value.value - 5.3e-3) < 1e-12
    assert all(m.sigma is None for m in apparatus.measurements.values())


def test_foucaults_twenty_raw_determinations_have_his_printed_mean():
    from simulation.datasets.light_speed import FOUCAULT_SERIES

    values = [float(v) for v in FOUCAULT_SERIES]
    assert len(values) == 20 and abs(sum(values) / 20 - 1026.47) < 0.01


def test_dodges_magnesium_fluoride_gives_1_3777_at_the_sodium_d_line_and_refuses_the_far_ultraviolet():
    from simulation.datasets.optics import mgf2

    n = mgf2()(nm(589.3))
    assert abs(n.value - 1.3777) < 1e-4 and n.radius < 1e-12
    with pytest.raises(ValueError):
        mgf2()(nm(190.0))
