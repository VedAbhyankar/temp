"""Tier 11b's copper tube as a stack of rings, the quasi-static ratio, the transformer, the
field's energy and the perfect ring (docs/plans/tier11b.md, commits 9 and 10)."""

import pytest

from engine.tier0_kinematics_scalar.quantity import (
    METRE,
    METRE_PER_SECOND,
    SECOND,
    Quantity,
    agrees,
)
from engine.tier2_dynamics.units import KILOGRAM, NEWTON
from engine.tier6_rotation.units import RADIAN_PER_SECOND
from engine.tier11a_charge.units import AMPERE, AMPERE_METRE_SQUARED, OHM, TESLA
from engine.tier11b_induction import eddy, field_energy, quasi_static, transformer
from engine.tier11b_induction.ring import OHM_METRE, Ring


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


def test_a_magnet_passing_at_v_has_ratio_v_over_c_and_a_bound_proven_for_its_kind():
    # Re-opened at Tier 11c (A11.26, A11.48): a magnet dropped 0.1 m in the Earth's pull,
    # 9.80665 m/s^2, passes a ring at sqrt(2 g h) = 1.40047 m/s; across the 0.1 m scene its
    # time scale is l / v, so epsilon = v / c = 4.6715e-9 exactly. The bound is proven for
    # each kind of source in uniform motion and is the kind's own: beta^2 / (1 - beta^2) =
    # 2.18e-17 for a point charge, (gamma - 1)(1 + 6 gamma) = 7.64e-17 for the point magnet,
    # 11a's present_dipole_bound. A ring off its axis, and a changing source, give the
    # error's order, 2.18e-17, labelled an estimate
    from engine.tier0_kinematics_scalar.quantity import METRE_PER_SECOND
    from engine.tier1_vectors.vector import Vector3
    from engine.tier11a_charge import magnetic

    v = Quantity((2.0 * 9.80665 * 0.1) ** 0.5, METRE_PER_SECOND)
    ratio = quasi_static.quasi_static_ratio(m(0.1), quasi_static.time_scale_of_passage(m(0.1), v))
    assert abs(ratio.value - v.value / 299792458.0) < 1e-22
    zero = 0.0 * v
    found = {kind: quasi_static.field_error(ratio, kind) for kind in quasi_static.SOURCES}
    magnet = magnetic.present_dipole_bound(Vector3(v, zero, zero))
    assert abs(found["magnet"]["size"].value - magnet.value) <= 1e-12 * magnet.value
    assert 7.63e-17 < found["magnet"]["size"].value < 7.64e-17
    assert 2.18e-17 < found["charge"]["size"].value < 2.19e-17
    assert 3.27e-17 < found["ring on its axis"]["size"].value < 3.28e-17
    assert [found[kind]["proven"] for kind in quasi_static.SOURCES] == [
        True, True, True, False, False
    ]  # fmt: skip
    with pytest.raises(ValueError, match="one of"):
        quasi_static.field_error(ratio, "a source")  # a bound is proven for a named kind
    fast = quasi_static.quasi_static_ratio(m(1.0), Quantity(1e-9, SECOND))  # 3.34: no limit
    with pytest.raises(ValueError, match="surely below 1"):
        quasi_static.field_error(fast, "charge")


def test_a_carried_magnets_e_leaves_out_its_electric_dipole_and_no_emf_changes():
    # Re-opened at Tier 11c (A11.26): a 1 A m^2 magnet carried at 1 m/s along its moment
    # carries the electric dipole p = v x m / c^2. 11b's E, (v . grad) A, plus that dipole's
    # field is the exact -v x B0 to first order; the dipole's field has no curl, so its work
    # round a ring is zero and the EMF is unchanged
    import math

    from engine.tier0_kinematics_scalar.quantity import METRE_PER_SECOND
    from engine.tier1_vectors.vector import Vector
    from engine.tier11a_charge.magnetic import PointDipole
    from engine.tier11a_charge.units import MU0
    from engine.tier11b_induction import induced_field as induced

    one = Quantity(1.0, AMPERE_METRE_SQUARED)
    dipole = PointDipole(Vector(m(0.0), m(0.0), m(0.1)), Vector(0.0 * one, 0.0 * one, one))
    w = 1.0
    speed = Vector(*(Quantity(x, METRE_PER_SECOND) for x in (w, 0.0, 0.0)))
    carried = induced.CarriedMagnet(dipole, speed)
    c2 = 299792458.0**2
    p = (0.0, -w / c2, 0.0)  # v x m / c^2 for v along x and m along z, C m
    k = MU0.value / (4.0 * math.pi) * c2  # 1 / (4 pi eps0) = (mu0 / 4 pi) c^2
    for place in ((0.03, 0.01, 0.02), (-0.02, 0.04, -0.05)):
        here = Vector(*(m(x) for x in place))
        E = [e.value for e in carried.electric_at(here)]
        B = [b.value for b in dipole.field_at(here)]
        r = (place[0], place[1], place[2] - 0.1)
        r2 = sum(x * x for x in r)
        pr = sum(a * b for a, b in zip(p, r))
        E_p = [k * (3.0 * pr * x / r2 - q) / (r2 * math.sqrt(r2)) for x, q in zip(r, p)]
        exact = (0.0, w * B[2], -w * B[1])  # -v x B0, v along x
        size = max(map(abs, exact))
        assert all(abs(a + b - x) < 1e-9 * size for a, b, x in zip(E, E_p, exact))
        assert max(abs(a) for a in E_p) > 0.1 * size  # the dipole's share is of E's size
    work = 0.0  # E_p round a 5 cm ring about the z axis: a gradient's work is zero
    for j in range(256):
        t = 2.0 * math.pi * (j + 0.5) / 256
        r = (0.05 * math.cos(t), 0.05 * math.sin(t), -0.1)
        r2 = sum(x * x for x in r)
        pr = sum(a * b for a, b in zip(p, r))
        E_p = [k * (3.0 * pr * x / r2 - q) / (r2 * math.sqrt(r2)) for x, q in zip(r, p)]
        work += (-E_p[0] * math.sin(t) + E_p[1] * math.cos(t)) * 0.05 * 2.0 * math.pi / 256
    assert abs(work) < 1e-12 * 0.05 * size
