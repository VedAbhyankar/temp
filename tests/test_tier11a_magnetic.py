"""Tier 11a: wires, loops and magnets by Biot-Savart; B as the curl of A; magnets in fields."""

import pytest

from engine.tier0_kinematics_scalar.quantity import (
    METRE,
    METRE_PER_SECOND,
    IndeterminateError,
    Quantity,
    agrees,
)
from engine.tier1_vectors import angles
from engine.tier1_vectors.angles import PI
from engine.tier1_vectors.vector import Vector2, Vector3
from engine.tier2_dynamics.units import NEWTON
from engine.tier5_gravitation import calculus
from engine.tier5_gravitation.calculus import sqrt
from engine.tier11a_charge import closed_form, dipole, lorentz, magnetic
from engine.tier11a_charge.units import AMPERE, AMPERE_METRE_SQUARED, COULOMB, MU0, TESLA

ONE_AMPERE = Quantity(1.0, AMPERE)
THIN = Quantity(1e-3, METRE)


def _m(*values):
    return (Vector2 if len(values) == 2 else Vector3)(*(Quantity(v, METRE) for v in values))


def _all_agree(a, b):
    return all(agrees(x, y) for x, y in zip(a, b))


def test_a_long_wires_field_times_the_distance_is_constant():
    # Biot and Savart, 1820: the push on a pole falls as 1/d from a long wire.
    wire = magnetic.WireSegment(_m(0.0, 0.0, -1000.0), _m(0.0, 0.0, 1000.0), ONE_AMPERE, THIN)
    expected = MU0 * ONE_AMPERE / (2.0 * PI)
    for d in (0.01, 0.02, 0.04):
        b = wire.field_at(_m(d, 0.0, 0.0))
        assert agrees(b[1] * Quantity(d, METRE), expected)  # round the wire, along +y at +x
    with pytest.raises(IndeterminateError):
        wire.field_at(_m(5e-4, 0.0, 0.0))  # within the wire's radius (A11.9)


def test_b_is_the_curl_of_a_and_has_no_divergence_in_space_and_in_a_plane():
    place = _m(0.3, 0.2, 0.1)
    sources = [
        magnetic.WireSegment(_m(0.0, 0.0, 0.0), _m(0.0, 0.0, 1.0), ONE_AMPERE, THIN),
        magnetic.PointDipole(_m(0.0, -0.5, 0.0), Vector3(*(Quantity(v, AMPERE_METRE_SQUARED)
                                                          for v in (0.1, 0.0, 0.2)))),  # fmt: skip
        magnetic.SlowCharge(Quantity(1e-6, COULOMB), _m(-0.2, 0.0, 0.3),
                            Vector3(*(Quantity(v, METRE_PER_SECOND) for v in (100.0, 50.0, 0.0)))),
        magnetic.UniformMagneticField(Vector3(*(Quantity(v, TESLA) for v in (0.0, 0.0, 1e-3)))),
    ]  # fmt: skip
    for source in sources:
        assert _all_agree(calculus.curl(source.vector_potential_at, place), source.field_at(place))
        div = calculus.divergence(source.field_at, place)
        assert div.lower <= 0.0 <= div.upper
    flat = magnetic.WireSegment(_m(0.0, 0.0), _m(1.0, 0.0), ONE_AMPERE, THIN)
    assert agrees(
        calculus.curl(flat.vector_potential_at, _m(0.3, 0.2)), flat.field_at(_m(0.3, 0.2))
    )


def test_a_loops_field_by_elliptic_integrals_meets_the_axis_formula_and_the_dipole_far_away():
    a, centre, axis = Quantity(0.1, METRE), _m(0.0, 0.0, 0.0), _m(0.0, 0.0, 1.0)
    loop = magnetic.Loop(centre, a, ONE_AMPERE, axis)
    z = Quantity(0.05, METRE)
    on_axis = MU0 * ONE_AMPERE * a * a / (2.0 * (a * a + z * z) * sqrt(a * a + z * z))
    assert agrees(loop.field_at(_m(0.0, 0.0, 0.05))[2], on_axis)
    off = _m(0.04, 0.03, 0.05)
    div = calculus.divergence(loop.field_at, off)
    assert div.lower <= 0.0 <= div.upper
    far = magnetic.PointDipole(centre, loop.moment())
    ratio = loop.field_at(_m(0.0, 0.0, 1.0))[2] / far.field_at(_m(0.0, 0.0, 1.0))[2]
    assert agrees(ratio * (1.01 * sqrt(Quantity(1.01))), Quantity(1.0))  # (1 + a^2/z^2)^(-3/2)


def test_parallel_currents_attract_with_amperes_force():
    pull = closed_form.parallel_wires_force(ONE_AMPERE, ONE_AMPERE, Quantity(1.0, METRE),
                                            Quantity(1.0, METRE))  # fmt: skip
    assert agrees(pull, Quantity(82.843e-9, NEWTON, radius=1e-12))  # (mu0 / 2 pi)(sqrt 2 - 1)
    per_metre = MU0 / (2.0 * PI)
    assert agrees(per_metre, Quantity(2.00000000109e-7, per_metre.dimension, radius=1e-17))


def test_orsteds_needle_turns_to_45_degrees_where_the_wires_field_meets_the_earths():
    # Orsted, 1820: about 45 degrees with the wire three-quarters of an inch above the needle.
    distance, horizontal = Quantity(0.01905, METRE), Quantity(1.7e-5, TESLA)  # chosen B_h
    current = 2.0 * PI * distance * horizontal / MU0
    assert agrees(current, Quantity(1.619, AMPERE, radius=1e-3))
    wire = magnetic.WireSegment(_m(-1000.0, 0.0, 0.01905), _m(1000.0, 0.0, 0.01905), current, THIN)
    north = Vector3(horizontal, Quantity(0.0, TESLA), Quantity(0.0, TESLA))
    field = wire.field_at(_m(0.0, 0.0, 0.0)) + north
    turned = angles.degrees(Quantity(45.0))
    needle = Quantity(1.0, AMPERE_METRE_SQUARED) * Vector3(
        angles.cos(turned), angles.sin(turned), Quantity(0.0)
    )
    torque = dipole.torque_on_dipole(needle, field)
    assert all(t.lower <= 0.0 <= t.upper for t in torque)  # at rest along the field


def test_two_coaxial_magnets_pull_with_three_mu0_m1_m2_over_two_pi_z_to_the_fourth():
    m = Quantity(1.0, AMPERE_METRE_SQUARED)
    up = Vector3(0.0 * m, 0.0 * m, m)
    source = magnetic.PointDipole(_m(0.0, 0.0, 0.0), up)
    force = dipole.force_on_dipole(up, _m(0.0, 0.0, 0.1), source.field_at)
    z = Quantity(0.1, METRE)
    assert agrees(-force[2], 3.0 * MU0 * m * m / (2.0 * PI * z * z * z * z))


def test_magnetic_forces_between_two_moving_charges_are_no_equal_and_opposite_pair():
    q, v, d = Quantity(1e-6, COULOMB), Quantity(1e6, METRE_PER_SECOND), Quantity(1.0, METRE)
    zero_v = 0.0 * v
    first = (_m(-1.0, 0.0, 0.0), Vector3(v, zero_v, zero_v))  # toward the second
    second = (_m(0.0, 0.0, 0.0), Vector3(zero_v, v, zero_v))
    on_second = lorentz.magnetic_part(second[1], magnetic.SlowCharge(q, *first).field_at(second[0]))
    on_first = lorentz.magnetic_part(first[1], magnetic.SlowCharge(q, *second).field_at(first[0]))
    assert all(agrees(f, 0.0 * f) for f in q * on_second)  # the second feels none (A11.13)
    assert agrees(-(q * on_first)[1], MU0 / (4.0 * PI) * q * q * v * v / (d * d))


def test_a_flat_scene_refuses_a_magnet_in_its_plane_and_a_field_along_it():
    in_plane = Vector2(Quantity(1.0, AMPERE_METRE_SQUARED), Quantity(0.0, AMPERE_METRE_SQUARED))
    with pytest.raises(ValueError, match="A11.7|across the plane"):
        magnetic.PointDipole(_m(0.0, 0.0), in_plane)
    along = Vector2(Quantity(1.0, TESLA), Quantity(0.0, TESLA))
    v = Vector2(Quantity(1.0, METRE_PER_SECOND), Quantity(0.0, METRE_PER_SECOND))
    with pytest.raises(TypeError):
        lorentz.magnetic_part(v, along)
    with pytest.raises(ValueError):
        magnetic.Loop(_m(0.0, 0.0), Quantity(0.1, METRE), ONE_AMPERE, _m(0.0, 1.0))


def test_k_and_e_and_the_series_functions_hold_their_exact_values():
    import math

    from engine.tier11a_charge import elliptic, functions

    assert agrees(elliptic.k_integral(Quantity(0.25)), Quantity(1.6857503548, radius=1e-10))
    assert agrees(elliptic.e_integral(Quantity(0.25)), Quantity(1.4674622093, radius=1e-10))
    assert agrees(elliptic.k_integral(Quantity(0.0)), 0.5 * PI)
    for x in (-30.0, -1.0, 0.3, 5.0, 700.0):
        assert agrees(functions.exp(Quantity(x)), Quantity(math.exp(x), radius=4e-16 * math.exp(x)))
    for x in (1e-30, 0.5, 2.0, 1e30):
        assert agrees(functions.log(Quantity(x)), Quantity(math.log(x), radius=1e-14))
    for x in (-3.0, 0.2, 0.9, 40.0):
        assert agrees(functions.atan(Quantity(x)), Quantity(math.atan(x), radius=1e-15))


# --- Re-opened at Tier 11c: the present field's error, bounded (A11.8, A11.48) --------------


def _speed(*values):
    return Vector3(*(Quantity(v, METRE_PER_SECOND) for v in values))


def test_the_present_field_of_bohrs_electron_errs_by_at_most_5_3_parts_in_10_5():
    # Bohr's electron moves at alpha c, alpha = 7.2973525643(11) x 10^-3 (CODATA 2022): its
    # present field errs by at most alpha^2 / (1 - alpha^2) = 5.3254 x 10^-5 of itself while
    # it moves uniformly; the acceleration's share, a r / c^2 = alpha^2 on its orbit, is not
    # in the bound and is the same size, estimated
    alpha = 7.2973525643e-3
    bound = magnetic.present_field_bound(_speed(alpha * 299792458.0, 0.0, 0.0))
    assert abs(bound.value - alpha**2 / (1.0 - alpha**2)) < 1e-12
    assert 5.3253e-5 < bound.value < 5.3255e-5
    with pytest.raises(ValueError, match="A11.8"):
        magnetic.SlowCharge(Quantity(1e-6, COULOMB), _m(0.0, 0.0, 0.0), _speed(3e8, 0.0, 0.0))


def test_the_present_field_at_half_light_lies_within_its_bound_of_heavisides():
    # A 1 uC charge at c/2: Heaviside's exact field (Tier 11c) is 0.75 of Coulomb's ahead of
    # it and 1.1547 across; the slow charge's B, v x E_Coulomb / c^2, differs from the exact
    # v x E / c^2 by the same factor, within the bound 1/3 (A11.48)
    import math

    from engine.tier11c_fields_that_move.field_momentum import heaviside_floats

    c, q, v = 299792458.0, 1e-6, 0.5 * 299792458.0
    slow = magnetic.SlowCharge(Quantity(q, COULOMB), _m(0.0, 0.0, 0.0), _speed(v, 0.0, 0.0))
    assert abs(slow.bound.value - 1.0 / 3.0) < 1e-12
    k = 1.0 / (4.0 * math.pi * (1.0 / (MU0.value * c * c)))
    for place in ((0.0, 1.0, 0.0), (0.0, 0.0, 2.0), (0.6, 0.8, 0.0), (1.0, 1.0, 1.0)):
        _, exact = heaviside_floats(q, (0.0, 0.0, 0.0), (v, 0.0, 0.0), place, c, k)
        present = slow.field_at(_m(*place))
        size = math.sqrt(sum(b.value**2 for b in present))
        gap = math.sqrt(sum((b.value - e) ** 2 for b, e in zip(present, exact)))
        assert gap <= slow.bound.value * size


def test_a_loops_field_at_a_ranged_place_holds_the_field_at_every_place_in_the_range():
    # Re-opened for the magnetic bottle: a charge's place carries the range of the steps so far
    # (1e-7 m after a few), and the AGM, whose c never fell below its stop, refused it.
    centre, axis, a = _m(0.0, 0.0, 0.0), _m(0.0, 0.0, 1.0), Quantity(0.5, METRE)
    loop = magnetic.Loop(centre, a, Quantity(1.0e5, AMPERE), axis)
    nominal = _m(0.0148, 0.0, 0.3)
    ranged = Vector3(
        Quantity(0.0148, METRE, radius=1e-7),
        Quantity(0.0, METRE, radius=1e-7),
        Quantity(0.3, METRE),
    )
    at_ends = [
        loop.field_at(Vector3(Quantity(x, METRE), Quantity(0.0, METRE), Quantity(0.3, METRE)))
        for x in (0.0148 - 1e-7, 0.0148, 0.0148 + 1e-7)
    ]
    found = loop.field_at(ranged)
    assert all(agrees(found[2], end[2]) for end in at_ends)
    assert found[2].radius < 1e-3 * abs(found[2].value)  # a tight range
    assert agrees(found[2], loop.field_at(nominal)[2])
