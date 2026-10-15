"""Tier 11a: charge and Coulomb's law, gravitation's twin, and the shell's null test."""

import math

import pytest

from engine.tier0_kinematics_scalar.quantity import (
    METRE,
    METRE_PER_SECOND_SQUARED,
    Quantity,
    agrees,
    decimal,
)
from engine.tier1_vectors import angles
from engine.tier1_vectors.metric import EUCLIDEAN
from engine.tier1_vectors.vector import Vector2, Vector3
from engine.tier2_dynamics.units import KILOGRAM, NEWTON
from engine.tier5_gravitation import calculus
from engine.tier5_gravitation.units import EARTH_GM, EARTH_RADIUS, G
from engine.tier11a_charge import closed_form, coulomb, electrostatics
from engine.tier11a_charge.units import (
    COULOMB,
    COULOMB_CONSTANT,
    ELEMENTARY_CHARGE,
    PROTON_MASS,
    VOLT_PER_METRE,
)

MICRO = decimal("1e-6", COULOMB)


def _m(*values):
    return (Vector2 if len(values) == 2 else Vector3)(*(Quantity(v, METRE) for v in values))


def test_two_charged_pith_balls_on_threads_hang_apart():
    # The trigger from Tier 10: 1 g balls on 0.5 m threads in the Earth's pull, 50 nC each.
    g = EARTH_GM / (EARTH_RADIUS * EARTH_RADIUS)
    q, length, mass = decimal("50e-9", COULOMB), decimal("0.5", METRE), decimal("0.001", KILOGRAM)
    theta = closed_form.pith_ball_angle(q, length, mass, g)
    assert agrees(theta, Quantity(0.13177017, radius=1e-8))  # 7.54987 degrees
    d = 2.0 * length * angles.sin(theta)
    assert agrees(d, Quantity(0.131389, METRE, radius=1e-6))
    push = coulomb.coulomb_force(q, _m(0.0, 0.0), q, _m(d.value, 0.0))
    assert agrees(-push[0], Quantity(1.30155e-3, NEWTON, radius=1e-8))
    # The thread's pull balances the weight and the push: tan theta = F / (m g).
    tangent = angles.sin(theta) / angles.cos(theta)
    assert agrees(tangent * mass * g, (q * q * COULOMB_CONSTANT / (d * d)))


def test_like_charges_push_apart_and_unlike_pull_with_the_same_force():
    x1, x2 = _m(0.0, 0.0), _m(1.0, 0.0)
    like = coulomb.coulomb_force(MICRO, x1, MICRO, x2)
    unlike = coulomb.coulomb_force(MICRO, x1, -MICRO, x2)
    assert agrees(like[0], Quantity(-8.98755e-3, NEWTON, radius=1e-8))  # pushed away from 2
    assert agrees(unlike[0], -like[0]) and agrees(unlike[1], Quantity(0.0, NEWTON))
    reaction = coulomb.coulomb_force(MICRO, x2, MICRO, x1)
    assert agrees(reaction[0], -like[0])  # equal and opposite along the line
    energy = coulomb.coulomb_potential_energy(MICRO, x1, MICRO, x2)
    assert agrees(energy, Quantity(8.98755e-3, NEWTON * METRE, radius=1e-8))


def test_coulombs_law_is_gravitations_twin_and_10_to_the_36_stronger_between_protons():
    ratio = COULOMB_CONSTANT * ELEMENTARY_CHARGE * ELEMENTARY_CHARGE / (G * PROTON_MASS**2)
    assert agrees(ratio, Quantity(1.2356e36, radius=0.0001e36))


def test_inside_a_charged_shell_the_field_vanishes_only_for_the_inverse_square():
    centre, at, radius = _m(0.0, 0.0, 0.0), _m(0.5, 0.0, 0.0), Quantity(1.0, METRE)
    charge = decimal("1e-9", COULOMB)
    unit = COULOMB_CONSTANT * charge / (radius * radius)
    flat = electrostatics.Shell(centre, radius, charge).field_at(at)
    assert agrees(flat.magnitude(), Quantity(0.0, VOLT_PER_METRE))
    cavendish = electrostatics.Shell(centre, radius, charge, coulomb.Law(delta=1 / 50))
    assert agrees(cavendish.field_at(at)[0] / unit, Quantity(-3.9559e-3, radius=1e-7))  # inward
    maxwell = electrostatics.Shell(centre, radius, charge, coulomb.Law(delta=1 / 21600))
    assert agrees(maxwell.field_at(at)[0] / unit, Quantity(-9.1308e-6, radius=1e-9))
    plimpton = electrostatics.Shell(centre, radius, charge, coulomb.Law(delta=2e-9))
    assert plimpton.field_at(at)[0].upper < 0.0  # 3.94e-10 k Q / R^2, still resolved
    outside = electrostatics.Shell(centre, radius, charge).potential_at(_m(2.0, 0.0, 0.0))
    assert agrees(outside, COULOMB_CONSTANT * charge / Quantity(2.0, METRE))


def test_the_two_formulations_agree_and_the_field_has_no_curl_or_divergence_off_the_charges():
    positions = [_m(0.0, 0.0, 0.0), _m(0.2, 0.0, 0.0)]  # div E is a sum over three axes (A5.20)
    by_law = coulomb.ElectricInteraction({0: MICRO, 1: -MICRO}, formulation="force")
    by_potential = coulomb.ElectricInteraction({0: MICRO, 1: -MICRO})
    for a, b in zip(
        by_law.forces([None, None], positions, EUCLIDEAN),
        by_potential.forces([None, None], positions, EUCLIDEAN),
    ):
        assert all(agrees(x, y) for x, y in zip(a, b))
    place = _m(0.07, 0.11, 0.03)

    def field(at):
        return by_potential.field_at(at, None, positions, EUCLIDEAN)

    assert all(agrees(c, 0.0 * c) for c in calculus.curl(field, place))
    div = calculus.divergence(field, place)
    assert div.lower <= 0.0 <= div.upper
    summed = electrostatics.field_of(
        [electrostatics.PointCharge(positions[0], MICRO),
         electrostatics.PointCharge(positions[1], -MICRO)], place)  # fmt: skip
    assert all(agrees(x, y) for x, y in zip(summed, field(place)))


def test_the_interaction_keeps_its_charges_and_refuses_a_member_without_one():
    pair = coulomb.ElectricInteraction({0: MICRO, 3: -2.0 * MICRO})
    assert pair.members() == [0, 3]
    assert agrees(pair.total_charge(), -MICRO)
    with pytest.raises(ValueError, match="A11.1|members"):
        pair.forces([None] * 3, [_m(0.0, 0.0), _m(1.0, 0.0), _m(2.0, 0.0)], EUCLIDEAN)


def test_in_a_universe_where_like_charges_attract_the_pith_balls_hang_together():
    attract = coulomb.Law(sign=-1.0)
    assert attract.bent and not coulomb.OURS.bent
    pull = coulomb.coulomb_force(MICRO, _m(0.0, 0.0), MICRO, _m(1.0, 0.0), attract)
    assert pull[0].lower > 0.0  # toward the other charge
    with pytest.raises(ValueError):
        g = Quantity(9.8, METRE_PER_SECOND_SQUARED)
        closed_form.pith_ball_angle(
            MICRO, Quantity(0.5, METRE), Quantity(1e-3, KILOGRAM), g, attract
        )


def test_the_constants_are_written_once_so_that_epsilon0_mu0_c_squared_is_one():
    from engine.tier1_vectors.angles import PI
    from engine.tier11a_charge.units import EPSILON0, MU0, SPEED_OF_LIGHT

    assert agrees(EPSILON0 * MU0 * SPEED_OF_LIGHT * SPEED_OF_LIGHT, Quantity(1.0))
    assert agrees(COULOMB_CONSTANT * 4.0 * PI * EPSILON0, Quantity(1.0))
    # epsilon0 = 1/(mu0 c^2) from CODATA 2022's mu0; NIST Value?ep0 prints 8.854 187 8188(14) x 10^-12
    assert agrees(EPSILON0, Quantity(8.8541878188e-12, EPSILON0.dimension, radius=1.4e-21))
    # k = mu0 c^2/(4 pi), worked here in exact fractions from the record's printed mu0 and its
    # three standard uncertainties (pi to a float, whose 1.2e-16 relative error is far inside)
    from fractions import Fraction

    from engine.tier0_kinematics_scalar.records import CODATA_2022

    mu0 = CODATA_2022["magnetic constant"]
    c_squared = Fraction(299792458) ** 2 / (4 * Fraction(math.pi))
    k_mid = float(Fraction(repr(mu0.value.value)) * c_squared)
    k_radius = float(3 * Fraction(repr(mu0.sigma.value)) * c_squared)
    assert agrees(COULOMB_CONSTANT, Quantity(k_mid, COULOMB_CONSTANT.dimension, radius=k_radius))


def test_an_environment_reads_gravitation_and_charge_apart_each_in_its_own_unit():
    # Tier 5's re-opening: two 1 kg bodies of 1 uC, 1 m apart, in gravitation and the
    # electric interaction; the field at a third place is read kind by kind.
    from engine.tier5_gravitation.fields import Environment, Gravitation

    made = Environment()
    made.add("gravitation", Gravitation(), {0, 1})
    made.add("electric", coulomb.ElectricInteraction({0: MICRO, 1: MICRO}), {0, 1})
    masses = [decimal("1", KILOGRAM)] * 2
    places = [_m(0.0, 0.0), _m(1.0, 0.0)]
    at = _m(0.5, 1.0)
    g = made.field_at(at, masses, places)
    e = made.field_at(at, masses, places, reads="electric")
    assert g.components[0].dimension == METRE_PER_SECOND_SQUARED
    assert e.components[0].dimension == VOLT_PER_METRE
    r = 1.25**0.5  # each body is sqrt(1.25) m from the place
    assert agrees(
        e.components[1], Quantity(2.0 * 8.9875517923e9 * 1e-6 / r**3, VOLT_PER_METRE, 1e-3)
    )
    assert agrees(
        g.components[1], Quantity(-2.0 * 6.6743e-11 / r**3, METRE_PER_SECOND_SQUARED, 1e-14)
    )
    phi = made.potential_at(at, masses, places, reads="electric")
    assert agrees(phi, Quantity(2.0 * 8.9875517923e9 * 1e-6 / r, phi.dimension, 1e-2))
