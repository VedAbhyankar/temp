"""Tier 11d: rays bent by graded air, turned by a drop and a prism, spread by dispersion, and
light scattered by the air: the mirage, the rainbow's 42°, Newton's spectrum, the blue sky."""

import pytest

from mathematics.core.quantity import DIMENSIONLESS, METRE, Quantity, agrees, decimal
from mathematics.geometry.vector import Vector2
from physics.electromagnetism.optics import deviation, graded, indices, scattering
from mathematics.special import trigonometric as functions

DEG = functions.PI / 180.0
UM2 = 1e-12  # square micrometres in square metres
PER_METRE = DIMENSIONLESS / METRE


def m(x):
    return Quantity(x, METRE)


def n_bk7():
    """N-BK7's Sellmeier formula, coefficients as simulation/datasets/optics.py holds them."""
    strengths = [decimal(t, DIMENSIONLESS) for t in ("1.03961212", "0.231792344", "1.01046945")]
    resonances = [
        Quantity(c * UM2, METRE * METRE) for c in (0.00600069867, 0.0200179144, 103.560653)
    ]
    return indices.Dispersion(
        "N-BK7", indices.sellmeier(strengths, resonances), m(0.3e-6), m(2.5e-6)
    )


def test_sellmeiers_formula_gives_n_bk7s_catalogue_indices_and_abbe_number():
    glass = n_bk7()
    n_d, n_f, n_c = glass(m(587.5618e-9)), glass(m(486.1327e-9)), glass(m(656.2725e-9))
    assert round(n_d.value, 5) == 1.51680
    assert round(glass(m(546.074e-9)).value, 5) == 1.51872
    assert round(indices.abbe_number(n_d, n_f, n_c).value, 2) == 64.17
    with pytest.raises(ValueError):
        glass(m(100e-9))


def test_cauchys_two_terms_through_two_lines_follow_sellmeier_between_them():
    glass = n_bk7()
    f, c = m(486.1327e-9), m(656.2725e-9)
    a, b = indices.cauchy_through((f, glass(f)), (c, glass(c)))
    middle = indices.cauchy(a, b)(m(587.5618e-9))
    assert abs(middle.value - glass(m(587.5618e-9)).value) < 2e-4


def test_the_primary_bow_lies_42_08_degrees_and_the_secondary_50_89_from_the_antisolar_point():
    water = decimal("1.3330", DIMENSIONLESS)
    assert round(functions.degrees(deviation.bow_radius(water, 1)).value, 2) == 42.08
    assert round(functions.degrees(deviation.bow_radius(water, 2)).value, 2) == 50.89
    descartes = functions.degrees(deviation.bow_radius(decimal("1.3350", DIMENSIONLESS), 1))
    assert abs(descartes.value - (41.0 + 47.0 / 60.0)) < 0.02


def test_the_least_deviation_by_bisection_holds_the_closed_forms_incidence():
    for k in (1, 2):
        closed = deviation.least_incidence(Quantity(1.333), k)
        assert agrees(closed, deviation.least_incidence_by_bisection(Quantity(1.333), k))


def test_red_lies_outside_violet_in_the_primary_and_inside_in_the_secondary():
    red, violet = Quantity(1.3311), Quantity(1.3435)
    assert deviation.bow_radius(red, 1).lower > deviation.bow_radius(violet, 1).upper
    assert deviation.bow_radius(red, 2).upper < deviation.bow_radius(violet, 2).lower


def test_a_prisms_least_deviation_gives_back_its_index_as_fraunhofer_measured_it():
    apex, n = DEG * 60.0, Quantity(1.5168)
    least = deviation.prism_least_deviation(n, apex)
    assert agrees(deviation.index_from_prism(apex, least), n)
    symmetric = (apex + least) * 0.5
    assert agrees(deviation.prism_deviation(symmetric, n, apex), least)
    assert deviation.prism_deviation(symmetric + DEG * 5.0, n, apex).lower > least.upper


def test_a_ray_where_n_squared_rises_linearly_is_a_parabola_and_verlet_follows_it_exactly():
    alpha = Quantity(3.2e-4, PER_METRE)
    angle = -DEG * 0.2
    path = graded.verlet_ray(graded.flat_gradient(alpha), Vector2(m(0.0), m(0.1)),
                             Vector2(functions.cos(angle), functions.sin(angle)), Quantity(1.0),
                             m(1.0), 40)  # fmt: skip
    beta = functions.cos(angle)
    curve = graded.parabola(m(0.1), functions.tan(angle), alpha, beta)
    for place in path[::10]:
        assert abs(place[1].value - curve(place[0]).value) < 1e-12


def test_over_a_hot_road_a_grazing_ray_turns_back_and_the_sky_is_seen_on_the_road():
    n_top = decimal("1.000268", DIMENSIONLESS)
    n_road = n_top - decimal("0.000016", DIMENSIONLESS)
    strata = graded.layered_air([m(0.0), m(0.1), m(10.0)], [n_road, n_top, n_top])
    steep = -DEG * 0.4
    shallow = -DEG * 0.3
    turned, ending = graded.trace_strata(strata, m(1.5), shallow, m(600.0))
    lowest = min(y.value for _, y, _ in turned)
    assert 0.0 < lowest < 0.1 and turned[-1][2].lower > 0.0  # it comes back up: the mirage
    assert ending == "run"
    assert graded.trace_strata(strata, m(1.5), steep, m(600.0))[1] == "ground"  # it meets the road


def test_blue_scatters_four_and_a_third_times_as_strongly_as_red():
    assert round(scattering.colour_ratio(m(450e-9), m(650e-9)).value, 2) == 4.35
    pattern, polarized = scattering.scattered_pattern(DEG * 90.0)
    assert agrees(polarized, Quantity(1.0)) and agrees(pattern, Quantity(0.5))


def test_the_air_mass_is_one_overhead_and_near_forty_at_the_horizon():
    earth, shell = m(6.371e6), m(8.0e3)
    assert agrees(scattering.air_mass(Quantity(0.0), earth, shell), Quantity(1.0))
    assert round(scattering.air_mass(DEG * 90.0, earth, shell).value) == 40
