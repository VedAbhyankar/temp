"""Tier 5 - vector calculus by dual numbers: the gradient of a scalar field, the
divergence and the curl of a vector field, each exact within its range.

The potential phi(x) = -G M / r of a 1e12 kg mass is a scalar field, one number
at each place, in J/kg: -6.6743 J/kg at (6, 8) m, 10 m away. Its gradient is a
vector field, in m/s^2: grad phi = G M x / r^3 = (0.400458, 0.533944) m/s^2,
pointing away from the mass, and the field is its negative, g = -grad phi,
pointing toward it. A 2 kg body there has U = m phi and F = -grad U = m g. The
field (x, y) / s^2 spreads out, div 2/s^2 and no curl; (-y, x) / s^2 turns, curl
2/s^2 and no divergence. A dual whose parts are duals of an earlier seed carries
second derivatives: d^2 phi / dx dy = -3 G M x y / r^5 comes out the same in
either order, and a derivative taken inside another never mixes with it.
"""

import pytest

from engine.tier0_kinematics_scalar.quantity import (
    DIMENSIONLESS,
    METRE,
    METRE_PER_SECOND_SQUARED,
    SECOND,
    Quantity,
    agrees,
    decimal,
)
from engine.tier1_vectors.metric import EUCLIDEAN
from engine.tier1_vectors.vector import Vector, Vector2, Vector3
from engine.tier1_vectors.vector import agrees as vectors_agree
from engine.tier2_dynamics.units import KILOGRAM
from engine.tier3_energy.units import JOULE
from engine.tier5_gravitation import calculus, fields, potential
from engine.tier5_gravitation.units import G
from registry_checks import missing_tests, uncited_enforcers

MS2 = METRE_PER_SECOND_SQUARED
PER_S2 = DIMENSIONLESS / (SECOND * SECOND)
BIG = decimal("1e12", KILOGRAM)


def at(x, y):
    return Vector2(decimal(x, METRE), decimal(y, METRE))


def phi(place):
    """The potential of 1e12 kg at the origin, -G M / r, in J/kg."""
    return fields.Gravitation().potential_at(place, [BIG], [at("0", "0")], EUCLIDEAN)


def test_the_gradient_of_the_potential_is_the_field_reversed_and_the_force_is_m_times_it():
    here = at("6", "8")
    grad = calculus.gradient(phi, here)
    assert grad.dimension == MS2  # J/kg per metre: N/kg = m/s^2
    # G M x / r^3 = 66.743 (6, 8) / 1000 m/s^2, pointing away from the mass
    assert vectors_agree(grad, Vector2(decimal("0.400458", MS2), decimal("0.533944", MS2)))
    g = fields.Gravitation().field_at(here, [BIG], [at("0", "0")], EUCLIDEAN)
    assert vectors_agree(g, -grad)  # the field is the negative gradient, toward the mass
    mass = decimal("2", KILOGRAM)
    force = potential.force_from(lambda place: mass * phi(place), here)  # F = -grad (m phi)
    assert vectors_agree(force, mass * g) and agrees(
        mass * phi(here), -(G * BIG * mass) / decimal("10", METRE)
    )
    assert (mass * phi(here)).dimension == JOULE


def test_divergence_and_curl_of_a_field_that_spreads_and_one_that_turns():
    rate = Quantity(1.0, PER_S2)
    spreading = lambda p: p * rate  # (x, y) / s^2  # noqa: E731
    turning = lambda p: Vector2(-p[1], p[0]) * rate  # (-y, x) / s^2  # noqa: E731
    here = at("3", "-2")
    assert agrees(calculus.divergence(spreading, here), 2.0 * rate)
    assert agrees(calculus.curl(spreading, here), 0.0 * rate)
    assert agrees(calculus.divergence(turning, here), 0.0 * rate)
    assert agrees(calculus.curl(turning, here), 2.0 * rate)
    # in three axes the curl is a vector: (-y, x, 0) turns about z
    solid = Vector3(decimal("1", METRE), decimal("2", METRE), decimal("3", METRE))
    about_z = lambda p: Vector3(-p[1], p[0], 0.0 * METRE) * rate  # noqa: E731
    assert vectors_agree(calculus.curl(about_z, solid), Vector3(0.0 * rate, 0.0 * rate, 2.0 * rate))
    assert agrees(calculus.divergence(lambda p: p * rate, solid), 3.0 * rate)
    # a field that does not depend on the place has an exact zero for each partial
    still = calculus.partial(lambda p: Vector2(1.0 * MS2, 2.0 * MS2), here, 0)
    assert all(c.value == 0.0 and c.radius == 0.0 and c.dimension == PER_S2 for c in still)
    with pytest.raises(ValueError):  # on a line a field has no curl
        calculus.curl(lambda p: p * rate, Vector(decimal("1", METRE)))


def test_second_derivatives_by_nested_duals_agree_in_either_order_and_seeds_never_mix():
    here = at("6", "8")
    # d^2 phi / dx dy = -3 G M x y / r^5 = -3 x 66.743 x 48 / 1e5 = -0.0961099 J/kg/m^2
    exact = -(3.0 * G * BIG * decimal("48", METRE * METRE)) / decimal("1e5", METRE**5)
    x_then_y = calculus.partial(lambda p: calculus.partial(phi, p, 0), here, 1)
    y_then_x = calculus.partial(lambda p: calculus.partial(phi, p, 1), here, 0)
    assert agrees(x_then_y, exact) and agrees(y_then_x, exact)
    assert abs(x_then_y.value + 0.0961099) < 1e-6
    # d/dx [x d/dx' (x + x')] = d/dx [x . 1] = 1: the inner seed takes the outer x as a
    # constant; a dual that mixed the two would give 2
    one = calculus.partial(
        lambda p: p[0] * calculus.partial(lambda q: p[0] + q[0], p, 0), at("1", "0"), 0
    )
    assert agrees(one, Quantity(1.0, METRE / METRE)) and one.radius == 0.0


def test_every_calculus_assumption_names_code_that_cites_it():
    from engine.tier5_gravitation.assumptions import ASSUMPTIONS

    [entry] = [a for a in ASSUMPTIONS if a.id == "A5.18"]
    assert uncited_enforcers([entry]) == [] and missing_tests([entry]) == []


def test_cached_sine_still_checks_dimension():
    """Re-opening 21 (rigour sweep S2): the cached sine checks the dimension first (A1.9).

    sin(Quantity(0.5)) caches the result, but sin(Quantity(0.5, METRE)) must refuse
    before returning the cached result, since angles must be dimensionless."""
    from engine.tier0_kinematics_scalar.quantity import DimensionError

    # Cache the dimensionless call
    result_dimensionless = calculus.sin(Quantity(0.5, DIMENSIONLESS))
    assert result_dimensionless.dimension == DIMENSIONLESS

    # The same value with a dimension must raise DimensionError
    with pytest.raises(DimensionError):
        calculus.sin(Quantity(0.5, METRE))


def test_dual_numbers_carry_sines_and_cosines_at_two_levels_of_nesting():
    """Re-opening 8 (Tier 10): d sin u = cos u du and d cos u = -sin u du, as calculus.sqrt
    does for roots. f(x) = sin(x) cos(x) at x = 0.7: f' = cos 2x = 0.169967, f'' = -2 sin 2x
    = -1.970899, each exact within its range; an angle of 20 rad is reduced by whole turns."""

    def f(p):
        return calculus.sin(p[0]) * calculus.cos(p[0])

    here = Vector(decimal("0.7", DIMENSIONLESS))
    first = calculus.partial(f, here, 0)
    second = calculus.partial(lambda p: calculus.partial(f, p, 0), here, 0)
    assert abs(first.value - 0.16996714290024104) < 1e-15 and first.radius < 1e-14
    assert abs(second.value + 1.9708994599769203) < 1e-14 and second.radius < 1e-13
    # sin(20) = 0.912945..., reduced by three turns with pi's own range carried
    far = calculus.sin(decimal("20", DIMENSIONLESS))
    assert abs(far.value - 0.9129452507276277) < 1e-14 and far.radius < 1e-13
    slope = calculus.partial(lambda p: calculus.cos(p[0]), Vector(decimal("20", DIMENSIONLESS)), 0)
    assert abs(slope.value + 0.9129452507276277) < 1e-14
