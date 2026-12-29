"""Tier 11b's copper tube as a stack of rings, the quasi-static ratio, the transformer, the
field's energy and the perfect ring (docs/project/plans/archive/tier11b.md, commits 9 and 10)."""

import pytest

from mathematics.core.quantity import METRE, METRE_PER_SECOND, SECOND, Quantity, agrees
from mathematics.core.units_dynamics import KILOGRAM, NEWTON
from mathematics.core.units_rotation import RADIAN_PER_SECOND
from physics.electromagnetism.charge.units import AMPERE, AMPERE_METRE_SQUARED, OHM, TESLA
from physics.electromagnetism.induction import eddy, field_energy, quasi_static, transformer
from physics.electromagnetism.induction.ring import OHM_METRE, Ring


def m(value):
    return Quantity(value, METRE)


MAGNET = Quantity(0.955, AMPERE_METRE_SQUARED)  # 1 cm^3 of 1.2 T remanence (chosen)
COPPER = Quantity(58e6, eddy.SIEMENS_PER_METRE)  # D11b.6: 1/(1/58 Ohm mm^2/m)
WEIGHT = Quantity(0.0075 * 9.80665, NEWTON)  # 7.5 g at the standard g, for the closed form


def test_the_thin_tube_formula_gives_4_226_cm_per_s():
    k = eddy.thin_tube_drag_coefficient(MAGNET, m(0.0075), m(0.0015), COPPER)
    assert abs(eddy.terminal_speed(WEIGHT, k).value - 0.0422638) < 1e-7


def test_the_ring_stack_agrees_with_the_walls_closed_form_and_leaves_the_thin_tube():
    tube = eddy.TubeOfRings(m(0.0075), m(0.009), COPPER)
    stack = tube.drag_coefficient(MAGNET)
    wall = eddy.drag_coefficient_of_wall(MAGNET, m(0.0075), m(0.009), COPPER)
    thin = eddy.thin_tube_drag_coefficient(MAGNET, m(0.0075), m(0.0015), COPPER)
    assert agrees(stack, wall)
    assert stack.radius < 0.01 * stack.value  # the refinement's estimate, below 1%
    assert (thin - wall).lower > 0.0  # at w/a = 0.2 the thin formula at a1 is 42% high
    # A thinner wall closes the gap: the wall's formula tends to the thin tube's.
    thin_wall = eddy.drag_coefficient_of_wall(MAGNET, m(0.0075), m(0.00751), COPPER)
    thin_limit = eddy.thin_tube_drag_coefficient(MAGNET, m(0.0075), m(0.00001), COPPER)
    assert abs(thin_wall.value / thin_limit.value - 1.0) < 0.003


def test_a_magnet_off_the_axis_is_refused():
    with pytest.raises(ValueError, match="symmetry"):
        eddy.TubeOfRings(m(0.0075), m(0.009), COPPER).drag_coefficient(MAGNET, m(0.001))


def test_the_falling_magnet_reaches_its_terminal_speed_and_the_rings_follow_their_emf():
    k = eddy.drag_coefficient_of_wall(MAGNET, m(0.0075), m(0.009), COPPER)
    mass = Quantity(0.0075, KILOGRAM)
    late = eddy.falling_speed(WEIGHT, mass, k, Quantity(0.3, SECOND))
    assert agrees(late, eddy.terminal_speed(WEIGHT, k).widened_by(Quantity(1e-9, METRE_PER_SECOND)))
    reynolds = eddy.magnetic_reynolds_number(COPPER, m(0.0015), late)
    assert reynolds.upper < 4e-3  # the resistive limit leaves out a share of this size


def test_the_triggers_quasi_static_ratio_is_3_3e_9():
    ratio = quasi_static.quasi_static_ratio(m(0.1), Quantity(0.1, SECOND))
    assert abs(ratio.value - 3.33564e-9) < 1e-14
    assert not quasi_static.flagged(ratio)
    fast = quasi_static.quasi_static_ratio(m(1.0), Quantity(1e-9, SECOND))
    assert quasi_static.flagged(fast)  # a nanosecond's change across a metre: outside 11b


def test_a_transformer_with_no_losses_tends_to_k_times_the_turns_ratio():
    ring = Ring(m(0.05), m(0.001))
    coils = transformer.Transformer.of_coaxial_coils(ring, 10, 100, m(0.01))
    assert agrees(coils.ideal_ratio, Quantity(10.0))
    lossless = transformer.Transformer(
        coils.primary, coils.secondary, coils.mutual, Quantity(0.0, OHM), Quantity(0.0, OHM)
    )
    drive = Quantity(2e5, RADIAN_PER_SECOND)
    huge = lossless.voltage_ratio(drive, Quantity(1e12, OHM))
    assert abs(huge.value / (coils.coupling * coils.ideal_ratio).value - 1.0) < 1e-6
    assert 0.0 < coils.efficiency(drive, Quantity(1e3, OHM)).value < 1.0


def test_the_field_holds_half_l_i_squared_as_b_squared_over_2_mu0():
    inductance, field, by_current, by_field = field_energy.long_solenoid(
        1e4 / m(1.0), Quantity(2.0, AMPERE), m(0.01) * m(0.01), m(0.5)
    )
    assert agrees(by_current, by_field)
    assert abs(field.value - 0.0251327) < 1e-6
    assert TESLA == field.dimension


def test_a_perfect_ring_pushes_a_magnet_at_most_7_877_mn_at_1_89_cm():
    perfect = Ring(m(0.05), m(0.001), Quantity(0.0, OHM_METRE))
    z = field_energy.place_of_largest_push(m(0.05))
    push = field_energy.perfect_ring_push(Quantity(1.0, AMPERE_METRE_SQUARED), perfect, z)
    assert abs(z.value - 0.0188982) < 1e-7
    assert abs(push.value - 7.877e-3) < 0.001e-3
    with pytest.raises(ValueError, match="keeps no flux"):
        field_energy.perfect_ring_push(MAGNET, Ring(m(0.05), m(0.001)), z)
