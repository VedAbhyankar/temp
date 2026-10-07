"""Tier 11c: the field of a point charge from its own past, its radiation, and the third
law between moving charges."""

import math

import pytest

from engine.tier0_kinematics_scalar.quantity import SECOND, Quantity, agrees, decimal
from engine.tier1_vectors.angles import PI
from engine.tier2_dynamics.units import KILOGRAM
from engine.tier11c_fields_that_move import radiation, retarded, units
from simulation.fields_that_move import FieldSpace

C = retarded.LIGHT


def test_a_charge_one_metre_away_feels_nothing_before_light_could_reach_it():
    # a charge at rest at the origin starts moving at t = 0; a test charge sits 1 m away
    q = 1e-9
    moving = retarded.Starting((0.0, 0.0, 0.0), (0.0, 0.1 * C, 0.0), 1e-9)
    still = retarded.Rest((0.0, 0.0, 0.0))
    light = 1.0 / C  # 3.33564 ns
    for t in (1e-9, 3.3e-9, light * (1.0 - 1e-9)):
        E, B = retarded.lienard_wiechert(q, moving, (1.0, 0.0, 0.0), t)
        E0, _ = retarded.lienard_wiechert(q, still, (1.0, 0.0, 0.0), t)
        assert all((a - b).lower <= 0.0 <= (a - b).upper for a, b in zip(E, E0))
        assert all(b.lower <= 0.0 <= b.upper for b in B)
    E, _ = retarded.lienard_wiechert(q, moving, (1.0, 0.0, 0.0), light + 0.5e-9)
    assert E[1].upper < 0.0  # the kink has arrived: a field across the line of sight
    # the instantaneous field moves at once, by the charge's present place
    E_now = retarded.coulomb_field(q, moving.position(1e-9), (1.0, 0.0, 0.0))
    assert E_now[1].upper < 0.0


def test_the_retarded_time_is_proven_and_unique_below_light():
    path = retarded.Oscillating((0.0, 0.0, 0.0), (0.01, 0.0, 0.0), 2 * math.pi * 1e8)
    tr = retarded.retarded_time(path, (10.0, 0.0, 0.0), 1e-7)
    assert tr.radius < 1e-20
    assert abs(tr.value - (1e-7 - 10.0 / C)) < 0.011 / C
    with pytest.raises(ValueError, match="A11.43"):
        retarded.Uniform((0.0, 0.0, 0.0), (C, 0.0, 0.0)).check()


def test_heavisides_field_points_to_where_the_charge_is_now():
    q, v = 1e-6, 0.9 * C
    path = retarded.Uniform((0.0, 0.0, 0.0), (v, 0.0, 0.0))
    gamma = 1.0 / math.sqrt(1.0 - 0.81)
    for place, ratio in (((0.0, 1.0, 0.0), gamma), ((1.0, 0.0, 0.0), 1.0 - 0.81)):
        E, _ = retarded.lienard_wiechert(q, path, place, 0.0)
        H = retarded.heaviside_field(q, (0.0, 0.0, 0.0), (v, 0.0, 0.0), place)
        coulomb = retarded.coulomb_field(q, (0.0, 0.0, 0.0), place)
        for a, b in zip(E, H):
            assert abs(a.value - b.value) <= a.radius + b.radius + 1e-9 * abs(b.value)
        size = math.hypot(*(e.value for e in E))
        assert size / math.hypot(*(e.value for e in coulomb)) == pytest.approx(ratio, rel=1e-9)
    assert round(gamma, 3) == 2.294 and round(1.0 - 0.81, 2) == 0.19


def test_a_rest_field_carried_by_lorentzs_transformation_is_the_retarded_field():
    # Coulomb's field carried at 0.9 c is Lienard and Wiechert's from the charge's past, at
    # four places; a magnet's carried field has E = -v x B exactly (A11.48)
    q, v = 1e-6, 0.9 * C
    path = retarded.Uniform((0.0, 0.0, 0.0), (v, 0.0, 0.0))
    k = retarded.K_RANGE[0]

    def coulomb(r):
        r2 = sum(x * x for x in r)
        return tuple(k * q * x / (r2 * math.sqrt(r2)) for x in r), (0.0, 0.0, 0.0)

    for place in ((0.0, 1.0, 0.0), (1.0, 0.0, 0.0), (0.3, -0.4, 1.2), (-2.0, 0.5, 0.1)):
        E, B = retarded.lienard_wiechert(q, path, place, 0.0)
        E2, B2 = retarded.boosted_floats(coulomb, (v, 0.0, 0.0), place)
        for exact, carried in ((E, E2), (B, B2)):
            size = math.sqrt(sum(a.value**2 for a in exact))
            for a, b in zip(exact, carried):
                assert abs(a.value - b) <= a.radius + 1e-12 * size
    E, B = retarded.moving_dipole_floats((0.3, 0.0, 1.0), (0.0, 0.0, 0.0), (v, 0.0, 0.0),
                                         (0.2, 0.5, -0.3))  # fmt: skip
    v_cross_B = (0.0, -v * B[2], v * B[1])
    assert all(abs(e + w) <= 1e-12 * max(map(abs, E)) for e, w in zip(E, v_cross_B))
    with pytest.raises(ValueError, match="A11.48"):  # no rest frame at light's speed
        retarded.boosted_floats(coulomb, (C, 0.0, 0.0), (0.0, 1.0, 0.0))


def test_the_third_law_fails_between_two_moving_charges():
    q, v = 1e-6, 0.5 * C
    one = retarded.Uniform((-1.0, 0.0, 0.0), (v, 0.0, 0.0))
    two = retarded.Uniform((0.0, 0.0, 0.0), (0.0, v, 0.0))
    F1 = retarded.force(q, *retarded.lienard_wiechert(q, two, (-1.0, 0.0, 0.0), 0.0), (v, 0, 0))
    F2 = retarded.force(q, *retarded.lienard_wiechert(q, one, (0.0, 0.0, 0.0), 0.0), (0, v, 0))
    in_mN = [round(1e3 * f.value, 4) for f in F1[:2] + F2[:2]]
    assert in_mN == [-10.3779, -2.5945, 6.7407, 0.0]
    total = [a + b for a, b in zip(F1, F2)]
    assert total[0].upper < 0.0 and total[1].upper < 0.0  # the sum is surely not zero


def test_two_charges_at_one_place_give_the_field_of_their_sum():
    """Point charges of 1 nC and 2 nC at one place, at rest or moving together at 0.6 c, read
    1 m and 0.5 m away: their field agrees with that of one charge of 3 nC, in the retarded
    and the instantaneous formulation (A11.43, A11.48)."""
    v = (0.6 * C, 0.0, 0.0)
    for make in (lambda: retarded.Rest((0.0, 0.0, 0.0)), lambda: retarded.Uniform((0, 0, 0), v)):
        for formulation in ("retarded", "instantaneous"):
            pair, one = FieldSpace(), FieldSpace()
            for space in (pair, one):
                space.set_formulation(formulation)
            pair.add_charge("a", 1e-9, make())
            pair.add_charge("b", 2e-9, make())
            one.add_charge("sum", 3e-9, make())
            for x in ((1.0, 0.0, 0.0), (0.3, 0.4, 0.0)):
                for both, single in zip(pair.field_at(x, 0.0), one.field_at(x, 0.0)):
                    assert all(agrees(a, b) for a, b in zip(both, single))
                    assert all(a.radius < 1e-6 * (abs(b.value) + 1.0) for a, b in zip(both, single))


def test_a_field_asked_at_a_charges_own_place_is_refused():
    """At R = 0 a point charge's field is undefined: a reading there is refused, naming the
    charge and A11.43, in place of an error from inside the arithmetic. Two charges whose
    paths cross at t = 0 push each other there without bound, and the force is refused; a
    nanosecond later they are 0.30 m apart and it is read (A11.43, A11.46)."""
    q, origin = 1e-9, (0.0, 0.0, 0.0)
    one = retarded.Uniform(origin, (0.6 * C, 0.0, 0.0))
    two = retarded.Uniform(origin, (0.0, 0.8 * C, 0.0))
    with pytest.raises(retarded.SourcePlaceError, match=r"own place.*\(A11.43\)"):
        retarded.lienard_wiechert(q, one, origin, 0.0)
    with pytest.raises(retarded.SourcePlaceError, match="A11.43"):
        retarded.lienard_wiechert(q, retarded.Rest((0.5, 0.0, 0.0)), (0.5, 0.0, 0.0), 1e-9)
    with pytest.raises(retarded.SourcePlaceError, match="A11.43"):
        retarded.coulomb_field(q, origin, origin)
    for formulation in ("retarded", "instantaneous"):
        space = FieldSpace()
        space.set_formulation(formulation)
        space.add_charge("one", q, one)
        space.add_charge("two", q, two)
        with pytest.raises(retarded.SourcePlaceError, match=r"charge 'one'.*\(A11.43\)"):
            space.field_at(origin, 0.0)
        with pytest.raises(retarded.SourcePlaceError, match=r"force on charge.*\(A11.43\)"):
            space.forces(0.0)
        forces = space.forces(1e-9)
        assert all(math.isfinite(f.value) and f.radius < 1e-12 for f in forces["one"])


def test_a_dipole_radiates_seventeen_watts_across_and_none_along():
    omega = 2 * PI * decimal("1e8", SECOND**-1)
    p0 = decimal("1e-9", radiation.COULOMB_METRE)
    power = radiation.dipole_power(p0, omega)
    assert round(power.value, 3) == 17.329 and power.radius < 1e-6
    broadside = radiation.dipole_intensity(p0, omega, decimal("10", units.METRE), Quantity(1.0))
    assert round(1e3 * broadside.value, 3) == 20.685
    assert round(radiation.far_zone(omega).value, 3) == 0.477
    # the retarded field of two driven charges agrees with the far-zone formula at 10 m
    q, w = 1e-7, omega.value
    plus = retarded.Oscillating((0.0, 0.0, 0.0), (0.005, 0.0, 0.0), w)
    minus = retarded.Oscillating((0.0, 0.0, 0.0), (-0.005, 0.0, 0.0), w)
    flux, n = 0.0, 16
    for k in range(n):
        t = 1e-6 + k / (n * 1e8)
        Ep, Bp = retarded.lienard_wiechert(q, plus, (0.0, 10.0, 0.0), t)
        Em, Bm = retarded.lienard_wiechert(-q, minus, (0.0, 10.0, 0.0), t)
        E = [a.value + b.value for a, b in zip(Ep, Em)]
        B = [a.value + b.value for a, b in zip(Bp, Bm)]
        flux += (E[2] * B[0] - E[0] * B[2]) / units.MU0.value / n  # S_y
    assert flux == pytest.approx(broadside.value, rel=0.02)
    along = retarded.lienard_wiechert(q, plus, (10.0, 0.0, 0.0), 1e-6)[0]
    assert abs(along[1].value) < 1e-6  # no field across the line of sight along the dipole


def test_an_electrons_radiation_reaction_time_is_six_yoctoseconds():
    tau = radiation.radiation_reaction_time(units.E_CHARGE, Quantity(9.1093837015e-31, KILOGRAM))
    assert round(tau.value * 1e24, 4) == 6.2664
    blue = (700.0 / 450.0) ** 4
    assert round(blue, 3) == 5.855  # why the sky is blue: omega^4
