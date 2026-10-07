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


def _gap_and_size(present, exact):
    import math

    size = math.sqrt(sum(b * b for b in present))
    return math.sqrt(sum((b - e) ** 2 for b, e in zip(present, exact))) / size


def test_a_magnet_at_a_tenth_of_light_errs_past_a_charges_bound_and_within_its_own():
    # A 1 A m^2 magnet at c/10 along its moment. Its exact field is its rest field carried by
    # Lorentz's transformation (11c's retarded.moving_dipole_floats). Ahead of it, on its
    # axis, the present field is gamma^3 = 1.01519 times the exact one: an error of 1 -
    # gamma^-3 = 0.014962, past a point charge's bound beta^2 / (1 - beta^2) = 0.010101 and
    # within the magnet's proven (gamma - 1)(1 + 6 gamma) = 0.035417 (A11.8). Across the
    # moment and the motion, at 24 places and 7 directions of the moment, every error lies
    # within that bound too
    import math

    from engine.tier11c_fields_that_move.retarded import moving_dipole_floats

    c = 299792458.0
    v = 0.1 * c
    gamma = 1.0 / math.sqrt(1.0 - 0.01)
    bound = magnetic.present_dipole_bound(_speed(v, 0.0, 0.0))
    assert abs(bound.value - (gamma - 1.0) * (1.0 + 6.0 * gamma)) < 1e-15
    assert 0.035416 < bound.lower and bound.upper < 0.035418
    charge = magnetic.present_field_bound(_speed(v, 0.0, 0.0))
    one = Quantity(1.0, AMPERE_METRE_SQUARED)
    worst = 0.0
    for moment in ((1, 0, 0), (0, 1, 0), (0, 0, 1), (1, 1, 0), (1, 0, 1), (0.6, 0.0, -0.8),
                   (0.3, 0.5, 0.8124)):  # fmt: skip
        m = Vector3(*(x * one for x in moment))
        magnet = magnetic.PointDipole(_m(0.0, 0.0, 0.0), m)
        for place in [(1.0, 0.0, 0.0), (-2.0, 0.0, 0.0), (0.0, 1.0, 0.0), (0.0, 0.0, 0.5)] + [
            (math.cos(t), math.sin(t) * math.cos(p), math.sin(t) * math.sin(p))
            for t in (0.2, 0.7, 1.3, 2.1, 2.9) for p in (0.0, 1.9, 4.0, 5.5)
        ]:  # fmt: skip
            present = [b.value for b in magnet.field_at(_m(*place))]
            _, exact = moving_dipole_floats(moment, (0.0, 0.0, 0.0), (v, 0.0, 0.0), place, c)
            error = _gap_and_size(present, exact)
            worst = max(worst, error)
            assert error <= bound.upper
    axis = magnetic.PointDipole(_m(0.0, 0.0, 0.0), Vector3(one, 0.0 * one, 0.0 * one))
    present = [b.value for b in axis.field_at(_m(1.0, 0.0, 0.0))]
    _, exact = moving_dipole_floats((1.0, 0.0, 0.0), (0.0, 0.0, 0.0), (v, 0.0, 0.0), (1, 0, 0), c)
    error = _gap_and_size(present, exact)
    assert abs(error - (1.0 - gamma**-3)) < 1e-12
    assert charge.upper < error < bound.lower  # the charge's bound fails a magnet; its own holds
    assert (
        0.0149 < worst <= 0.0150
    )  # the largest error found, 1.5 beta^2: the bound is 2.4 times it


def test_a_ring_moving_along_its_axis_errs_there_within_1_minus_gamma_to_the_minus_3():
    # A 5 cm ring of 1 A at c/10 along its axis: on the axis its exact field is the rest
    # field at gamma z, so the present field errs by at most 1 - gamma^-3 = 0.014962, proven
    # (A11.8). Off the axis the error is estimated: at four places 1 cm and more from the
    # wire it is at most 1.10 beta^2, of order beta^2
    import math

    from engine.tier11c_fields_that_move.retarded import boosted_floats

    c, a = 299792458.0, 0.05
    v = 0.1 * c
    ring = magnetic.Loop(_m(0.0, 0.0, 0.0), Quantity(a, METRE), ONE_AMPERE, _m(1.0, 0.0, 0.0))
    bound = magnetic.ring_axis_bound(_speed(v, 0.0, 0.0))
    assert abs(bound.value - (1.0 - (1.0 - 0.01) ** 1.5)) < 1e-15

    def rest(r):
        return (0.0, 0.0, 0.0), tuple(b.value for b in ring.field_at(_m(*r)))

    for z in (0.0, 0.02, 0.05, 0.2, 1.0):
        present = [b.value for b in ring.field_at(_m(z, 0.0, 0.0))]
        _, exact = boosted_floats(rest, (v, 0.0, 0.0), (z, 0.0, 0.0), c)
        assert _gap_and_size(present, exact) <= bound.upper
    estimate = 0.0
    for place in ((0.03, 0.03, 0.0), (0.05, 0.0, 0.07), (-0.1, 0.02, 0.02), (0.2, 0.1, 0.0)):
        present = [b.value for b in ring.field_at(_m(*place))]
        _, exact = boosted_floats(rest, (v, 0.0, 0.0), place, c)
        estimate = max(estimate, _gap_and_size(present, exact) / 0.01)
    assert 1.10 < estimate < 1.11  # of order beta^2: an estimate from four places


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
