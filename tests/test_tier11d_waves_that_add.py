"""Tier 11d: interference and diffraction, each closed form against its numbers.

Two slits 1.5 wavelengths apart are bright at 0° and 41.81°, dark at 19.47°; Newton's rings are
bright where the air is an odd number of quarter waves thick, and λ = 4 × (1/178 000 inch) is
570.8 nm; Arago's spot is as bright as the open wave; Michelson and Morley's 11 m arms at
30 km/s predict 0.4 fringe (docs/project/plans/archive/tier11d.md).
"""

import pytest

from mathematics.core.quantity import METRE, Quantity, agrees, decimal
from mathematics.core.quantity import METRE_PER_SECOND
from mathematics.geometry.vector import Vector2
from physics.electromagnetism.optics import diffraction, interference
from mathematics.special import trigonometric as functions

DEG = functions.PI / 180.0
NM = 1e-9
INCH = decimal("0.0254", METRE)


def length(x):
    return Quantity(x, METRE)


def test_two_slits_one_and_a_half_wavelengths_apart_give_the_plans_fringes():
    d, a, wavelength = length(1.5), length(0.0), length(1.0)
    bright = interference.double_slit(d, a, wavelength, functions.asin(Quantity(1 / 1.5)))
    dark = interference.double_slit(d, a, wavelength, functions.asin(Quantity(1 / 3)))
    assert bright.lower > 1.0 - 1e-12 and dark.upper < 1e-12
    angles = [
        round(functions.degrees(theta).value, 2) for _, theta in interference.orders(d, wavelength)
    ]
    assert angles == [-41.81, 0.0, 41.81]


def test_the_phasor_sum_of_two_point_sources_agrees_with_the_closed_form_far_away():
    d, wavelength, far = 1.5, 1.0, 1.0e6
    sources = [(Vector2(length(0.0), length(-d / 2)), Quantity(1.0)),
               (Vector2(length(0.0), length(d / 2)), Quantity(1.0))]  # fmt: skip
    for degrees in (0.0, 10.0, 19.47, 30.0, 41.81):
        theta = DEG * degrees
        at = Vector2(
            length(far * functions.cos(theta).value), length(far * functions.sin(theta).value)
        )
        summed = interference.field_at(sources, at, length(wavelength)).norm() * 0.25
        closed = interference.double_slit(length(d), length(0.0), length(wavelength), theta)
        assert abs(summed.value - closed.value) < 1e-5


def test_a_grating_of_many_slits_keeps_the_double_slits_maxima_and_sharpens_them():
    d, a, wavelength = length(2.0e-6), length(0.0), length(500 * NM)
    for _, theta in interference.orders(d, wavelength):
        assert interference.grating(10, d, a, wavelength, theta).lower > 1.0 - 1e-9
    beside = functions.asin(Quantity(0.25 + 0.025))  # one null past the first order
    assert interference.grating(10, d, a, wavelength, beside).upper < 1e-12
    assert interference.resolving_power(1000, 2).value == 2000.0


def test_young_turns_his_fringes_back_into_a_wavelength():
    yellow = Quantity(0.0000227 * 0.0254, METRE)
    spacing = interference.fringe_positions(length(0.2e-3), yellow, length(1.0), 2)
    assert round(yellow.value / NM, 1) == 576.6
    assert round((spacing[1] - spacing[0]).value * 1e3, 3) == 2.883


def test_newtons_rings_are_bright_at_odd_quarter_waves_and_dark_at_the_centre():
    wavelength = Quantity(4 * 0.0254 / 178000, METRE)
    assert round(wavelength.value / NM, 1) == 570.8
    radius = length(1.0)
    for m in range(1, 7):
        r = interference.newtons_ring(m, radius, wavelength, bright=True)
        gap = interference.gap_under_a_lens(radius, r)
        assert abs(gap.value / (0.0254 / 178000) - (2 * m - 1)) < 1e-4
    assert interference.newtons_ring(0, radius, wavelength, bright=False).value == 0.0


def test_a_michelson_mirror_moved_a_quarter_wave_turns_bright_to_dark():
    wavelength = length(589 * NM)
    assert interference.michelson(length(0.0), wavelength).lower > 1.0 - 1e-15
    assert interference.michelson(length(589 * NM / 2), wavelength).upper < 1e-15
    assert agrees(interference.fringes_counted(length(589 * NM * 50), wavelength), Quantity(100.0))


def test_the_ether_wind_predicts_four_tenths_of_a_fringe_for_michelson_and_morley():
    c = Quantity(299792458.0, METRE_PER_SECOND)
    shift = interference.ether_fringe_shift(length(11.0), Quantity(3.0e4, METRE_PER_SECOND),
                                            length(550 * NM), c)  # fmt: skip
    assert round(shift.value, 2) == 0.40
    with pytest.raises(ValueError):
        interference.ether_fringe_shift(length(11.0), c, length(550 * NM), c)


def test_poissons_spot_is_as_bright_as_the_open_wave_on_the_axis():
    a, z = length(1e-3), length(1.0)
    assert diffraction.disc_on_axis(a, z).lower > 0.999998
    numeric = diffraction.round_obstacle(a, length(0.0), z, length(500 * NM))
    assert agrees(numeric, diffraction.disc_on_axis(a, z))


def test_a_quarter_of_the_open_wave_reaches_the_line_of_an_edges_shadow():
    assert agrees(diffraction.edge(length(0.0), length(500 * NM), length(1.0)), Quantity(0.25))
    deep = diffraction.edge(length(-5e-3), length(500 * NM), length(1.0))
    v = 5e-3 * (2.0 / (500 * NM)) ** 0.5  # deep in the shadow, I falls as 1 / (2 pi^2 v^2)
    assert abs(deep.value * 2.0 * 3.141592653589793**2 * v * v - 1.0) < 0.02


def test_a_round_lens_resolves_one_point_twenty_two_wavelengths_over_its_diameter():
    j1 = functions.bessel_zero(1, 3.83)
    assert round(j1.value, 4) == 3.8317
    theta = diffraction.first_dark_ring(length(0.1), length(550 * NM))
    assert abs(theta.value / (550 * NM / 0.1) - 1.2197) < 1e-4
    assert diffraction.airy_pattern(length(0.05), length(550 * NM), theta).upper < 1e-12


def test_the_slits_integral_agrees_with_fresnels_integrals():
    width, wavelength, z = length(1e-4), length(500 * NM), length(0.5)
    for x in (0.0, 2e-5, 6e-5, 2e-4):
        closed = diffraction.slit(width, length(x), wavelength, z)
        summed = diffraction.line_aperture(
            [(length(-5e-5), length(5e-5))], length(x), z, wavelength
        )
        assert abs(summed.norm().value - closed.value) < 2e-3
