"""Tier 11d: polarization and Malus's law, guided light, Cherenkov's cone, and the what-if of a
negative index, whose flat slab focuses every ray of a point to one point."""

import pytest

from mathematics.core.quantity import METRE, Quantity, agrees
from mathematics.geometry.vector import Vector2
from mathematics.special import trigonometric as functions
from physics.electromagnetism.optics import guides, interference, polarization, rays

DEG = functions.PI / 180.0
C = Quantity(299792458.0, guides.METRE_PER_SECOND)


def m(x):
    return Quantity(x, METRE)


def test_malus_law_is_the_polarizers_matrix_on_a_polarized_beam():
    for degrees in (0.0, 30.0, 45.0, 60.0, 90.0):
        found = polarization.through(
            [polarization.polarizer(DEG * degrees)], polarization.linear(Quantity(0.0))
        )
        assert agrees(found, polarization.malus(DEG * degrees))


def test_a_third_polarizer_between_two_crossed_ones_lets_an_eighth_through():
    crossed = [polarization.polarizer(Quantity(0.0)), polarization.polarizer(DEG * 90.0)]
    assert polarization.through(crossed).upper < 1e-15
    three = [crossed[0], polarization.polarizer(DEG * 45.0), crossed[1]]
    assert agrees(polarization.through(three), Quantity(0.125))
    assert agrees(polarization.through(crossed[:1]), Quantity(0.5))


def test_a_quarter_wave_plate_at_45_degrees_turns_linear_light_circular():
    plate = polarization.wave_plate(DEG * 45.0, functions.HALF_PI)
    beam = plate(polarization.linear(Quantity(0.0)))
    assert agrees(beam.x.norm(), Quantity(0.5)) and agrees(beam.y.norm(), Quantity(0.5))
    for degrees in (0.0, 30.0, 70.0):  # every polarizer passes half of circular light
        found = polarization.through([polarization.polarizer(DEG * degrees)], beam)
        assert agrees(found, Quantity(0.5))


def test_a_fibres_acceptance_and_its_single_mode_below_v_2_405():
    na = guides.numerical_aperture(1.4475, 1.4440)
    assert round(na.value, 4) == 0.1006
    assert round(functions.degrees(guides.acceptance_angle(1.4475, 1.4440)).value, 2) == 5.77
    v = guides.v_number(m(4.1e-6), m(1.55e-6), 1.4475, 1.4440)
    assert guides.single_mode(v)
    assert not guides.single_mode(guides.v_number(m(25e-6), m(0.85e-6), 1.4475, 1.4440))


def test_glass_in_air_turns_every_ray_round_a_bend_of_five_half_widths():
    assert agrees(guides.least_bend_radius(m(1e-3), 1.5, 1.0), m(5e-3))


def test_plates_ten_centimetres_apart_cut_off_below_1_49896_gigahertz():
    cutoff = guides.plate_cutoff(m(0.1), 1, C)
    assert round(cutoff.value / 1e9, 5) == 1.49896
    assert guides.guided_speed(cutoff * 2.0, cutoff, C).upper < C.value
    with pytest.raises(ValueError):
        guides.guided_speed(cutoff * 0.5, cutoff, C)
    assert guides.decay_length(cutoff * 0.5, cutoff, C).value < 0.1


def test_cherenkovs_cone_lies_at_51_32_degrees_for_beta_0_8_in_n_2():
    assert (
        round(
            functions.degrees(interference.cherenkov_angle(Quantity(2.0), Quantity(0.8))).value, 2
        )
        == 51.32
    )
    with pytest.raises(ValueError):
        interference.cherenkov_angle(Quantity(1.0), Quantity(0.8))


def slab(negative):
    """A slab of index -1 from x = 1 m to x = 3 m in air, each face's normal facing the air."""
    entry = rays.Flat(Vector2(m(1.0), m(0.0)), Vector2(Quantity(-1.0), Quantity(0.0)), m(10.0))
    leave = rays.Flat(Vector2(m(3.0), m(0.0)), Vector2(Quantity(1.0), Quantity(0.0)), m(10.0))
    return [rays.Surface(face, 1.0, -1.0, name=name, negative=negative)
            for face, name in ((entry, "entry"), (leave, "exit"))]  # fmt: skip


def test_matter_refuses_a_negative_index_unless_the_what_if_allows_it():
    with pytest.raises(ValueError):
        rays.trace(Vector2(m(0.0), m(0.0)), Vector2(Quantity(1.0), Quantity(0.2)), slab(False))


def test_a_slab_of_index_minus_one_images_a_point_perfectly_with_no_reflection():
    source = Vector2(m(0.0), m(0.0))  # 1 m before a 2 m slab: the image 1 m behind it, at x = 4
    for slope in (0.1, 0.4, 0.9):
        path = rays.trace(source, Vector2(Quantity(1.0), Quantity(slope)), slab(True))[0]
        assert path.events[:2] == ["refracted at entry", "refracted at exit"]
        assert agrees(path.power, Quantity(1.0))  # matched: nothing reflects
        assert agrees(
            rays.axis_crossing(path, source, Vector2(Quantity(1.0), Quantity(0.0))), m(4.0)
        )
        to_image = (Vector2(m(4.0), m(0.0)) - path.points[-1]).magnitude()
        assert abs((path.optical_length + to_image).value) < 1e-12  # every ray: zero, in phase
