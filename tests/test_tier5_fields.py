"""The environment at Tier 5: fields that act on the bodies registered to them,
in a space whose metric is chosen, each field formulated as a force or as a
potential.

A uniform field gives each member m g in either formulation. Gravitation pulls a
1 kg body 10 m from a 1e12 kg one with G M m / r^2 = 0.667 N toward it: in
Euclidean space the force law and -grad of -G M m / r agree. In taxicab space
they part. The force -grad of -G M m / (|dx| + |dy|) at (6, 8) m points along
(-1, -1), off the line between the bodies; the force law still points along the
line, and has a curl there, 0.0104 1/s^2, so it is the negative gradient of no
energy. So the potential formulation keeps energy and breaks angular momentum,
and the force formulation keeps angular momentum and breaks energy, as the
environment's laws say, and as a run of an orbit shows. In three axes the field
has no divergence in empty space, Gauss's law; in a plane the inverse square has
G M / r^3.
"""

import pytest

from mathematics.core.quantity import (
    DIMENSIONLESS,
    METRE,
    METRE_PER_SECOND,
    METRE_PER_SECOND_SQUARED,
    SECOND,
    IndeterminateError,
    agrees,
    decimal,
)
from mathematics.geometry.metric import CHEBYSHEV, EUCLIDEAN, MANHATTAN
from mathematics.geometry.vector import Vector2, Vector3
from mathematics.geometry.vector import agrees as vectors_agree
from physics.dynamics.particle import Particle
from mathematics.core.units_dynamics import KILOGRAM, NEWTON
from mathematics.analysis import calculus
from physics.gravitation import fields, gravity, laws as integrators
from physics.gravitation.units import G
from registry_checks import missing_tests, uncited_enforcers
from simulation import world as world_module

MS, MS2 = METRE_PER_SECOND, METRE_PER_SECOND_SQUARED
PER_S2 = DIMENSIONLESS / (SECOND * SECOND)
EARTH = Vector2(0.0 * MS2, decimal("-9.8", MS2))
BIG, SMALL = decimal("1e12", KILOGRAM), decimal("1", KILOGRAM)


def at(x, y="0"):
    return Vector2(decimal(x, METRE), decimal(y, METRE))


def test_a_uniform_field_gives_each_member_m_g_in_either_formulation():
    for formulation in fields.FORMULATIONS:
        field = fields.UniformField(EARTH, formulation)
        [force] = field.forces([decimal("2", KILOGRAM)], [at("3", "4")], EUCLIDEAN)
        assert vectors_agree(force, Vector2(0.0 * NEWTON, decimal("-19.6", NEWTON)))
    with pytest.raises(ValueError):
        fields.UniformField(EARTH, "wish")


def test_in_euclidean_space_the_force_law_and_the_gradient_agree():
    masses, places = [BIG, SMALL], [at("0"), at("6", "8")]
    by_law = fields.Gravitation("force").forces(masses, places, EUCLIDEAN)
    by_gradient = fields.Gravitation("potential").forces(masses, places, EUCLIDEAN)
    expected = gravity.force(SMALL, places[1], BIG, places[0])
    assert vectors_agree(by_law[1], expected) and vectors_agree(by_gradient[1], expected)
    assert vectors_agree(by_law[0] + by_law[1], Vector2(0.0 * NEWTON, 0.0 * NEWTON))


def test_in_taxicab_space_the_gradient_leaves_the_line_and_the_force_law_keeps_it():
    masses, places = [BIG, SMALL], [at("0"), at("6", "8")]
    by_gradient = fields.Gravitation("potential").forces(masses, places, MANHATTAN)[1]
    by_law = fields.Gravitation("force").forces(masses, places, MANHATTAN)[1]
    assert agrees(by_gradient[0], by_gradient[1])  # along (-1, -1): off the line (6, 8)
    assert agrees(by_law[0] * 8.0, by_law[1] * 6.0)  # along the line (6, 8)
    gravitation = fields.Gravitation("potential")
    assert gravitation.conservative(MANHATTAN) and not gravitation.central(MANHATTAN)
    by_force = fields.Gravitation("force")
    assert by_force.central(MANHATTAN) and not by_force.conservative(MANHATTAN)


def test_an_environment_sums_the_fields_that_are_on_over_their_members():
    env = fields.Environment()
    env.add("uniform field", fields.UniformField(EARTH), members={0})
    env.add("gravitation", fields.Gravitation(), members={0, 1})
    masses, places = [SMALL, BIG], [at("10"), at("0")]
    forces = env.forces(masses, places)
    pull = gravity.force(SMALL, places[0], BIG, places[1])
    assert vectors_agree(forces[0], pull + EARTH * SMALL)
    assert vectors_agree(forces[1], -pull)  # not a member of the uniform field: no weight
    env.active["gravitation"] = False
    assert vectors_agree(env.forces(masses, places)[0], EARTH * SMALL)
    assert env.forces(masses, places)[1] is None  # no acting field holds it


def test_the_laws_an_environment_promises_follow_its_fields_and_metric():
    env = fields.Environment(MANHATTAN)
    env.add("gravitation", fields.Gravitation("potential"), members={0, 1})
    laws = env.laws()
    assert laws["energy"][0] and laws["momentum"][0] and not laws["angular momentum"][0]
    env.fields["gravitation"].formulation = "force"
    laws = env.laws()
    assert not laws["energy"][0] and laws["angular momentum"][0]
    env.add("uniform field", fields.UniformField(EARTH), members={0})
    assert not env.laws()["momentum"][0]
    assert not any(expected for expected, _ in env.laws(outside_forces=True).values())


def test_the_potential_is_a_scalar_field_and_the_field_its_negative_gradient():
    # phi(x) = -G M / r is one number at each place, in J/kg; g = -grad phi is a vector at
    # each place, in m/s^2: 5 m from 1e12 kg, phi = -13.349 J/kg and |g| = G M / r^2 =
    # 2.6697 m/s^2 toward the mass, along (-0.6, -0.8) from (3, 4)
    where, masses, places = at("3", "4"), [BIG], [at("0")]
    for formulation in fields.FORMULATIONS:
        field = fields.Gravitation(formulation)
        phi = field.potential_at(where, masses, places, EUCLIDEAN)
        g = field.field_at(where, masses, places, EUCLIDEAN)
        assert abs(phi.value + 13.3486) < 1e-3 and phi.dimension == (
            METRE * METRE / SECOND / SECOND
        )
        assert vectors_agree(g, Vector2(decimal("-1.601832", MS2), decimal("-2.135776", MS2)))
    # in taxicab space the potential's -grad points along (-1, -1), the law along the line
    by_gradient = fields.Gravitation("potential").field_at(where, masses, places, MANHATTAN)
    by_law = fields.Gravitation("force").field_at(where, masses, places, MANHATTAN)
    assert agrees(by_gradient[0], by_gradient[1]) and agrees(by_law[0] * 4.0, by_law[1] * 3.0)
    # a uniform field's potential is -g . x, zero at the origin: 3 m up, 29.4 J/kg
    uniform = fields.UniformField(EARTH)
    assert agrees(uniform.potential_at(at("0", "3"), [], [], EUCLIDEAN), decimal("29.4", MS * MS))
    assert vectors_agree(uniform.field_at(at("0", "3"), [], [], EUCLIDEAN), EARTH)


def test_the_taxicab_force_law_has_a_curl_so_it_is_the_negative_gradient_of_no_energy():
    # g = G M d / (|dx| + |dy|)^3, d from the place to the mass: curl g = dg_y/dx - dg_x/dy
    # = 3 G M (d_y sgn d_x - d_x sgn d_y) / r^4 = 3 G M (2 m) / (14 m)^4 = 0.0104243 1/s^2 at
    # (6, 8) m from 1e12 kg, its range 1.6e-6 1/s^2 each way, G's 22 parts per million
    law = fields.Gravitation("force")
    curl = law.curl_at(at("6", "8"), [BIG], [at("0")], MANHATTAN)
    exact = 3.0 * G * BIG * decimal("2", METRE) / decimal("38416", METRE**4)
    assert curl.dimension == PER_S2 and agrees(curl, exact) and curl.lower > 0.0
    assert abs(curl.value - 0.0104243) < 1e-7 and curl.radius < 5e-6  # G's 3 sigma
    # and in chebyshev space, -3 G M d_x sgn d_y / d_y^4 = -0.293304 1/s^2 there
    assert law.curl_at(at("6", "8"), [BIG], [at("0")], CHEBYSHEV).upper < 0.0
    # the environment's verdict on energy is computed from the curl, and quotes it
    env = fields.Environment(MANHATTAN)
    env.add("gravitation", law, members={0, 1})
    expected, reason = env.laws(masses=[BIG, SMALL], positions=[at("0"), at("6", "8")])["energy"]
    assert not expected and "curl" in reason and "0.0104243" in reason
    kind, where, found = env.curl_found([BIG, SMALL], [at("0"), at("6", "8")])
    assert (kind, where) == ("gravitation", 1) and agrees(found, exact)


def test_the_euclidean_law_and_every_gradient_have_no_curl_where_phi_is_smooth():
    euclidean = fields.Gravitation("force").curl_at(at("6", "8"), [BIG], [at("0")], EUCLIDEAN)
    assert agrees(euclidean, 0.0 * PER_S2) and euclidean.radius < 1.5e-5
    # the potential formulation's field is -grad phi; its curl, by nested duals, holds the
    # zero that the symmetry d2phi/dxdy = d2phi/dydx gives, in every metric off the kinks
    for metric in (EUCLIDEAN, MANHATTAN, CHEBYSHEV):
        curl = fields.Gravitation("potential").curl_at(at("6", "8"), [BIG], [at("0")], metric)
        assert agrees(curl, 0.0 * PER_S2)
    # on the line x = 0 through the mass |dx| has a kink: phi has no slope there, and no curl
    with pytest.raises(IndeterminateError):
        fields.Gravitation("potential").curl_at(at("0", "8"), [BIG], [at("0")], MANHATTAN)
    env = fields.Environment(EUCLIDEAN)
    env.add("gravitation", fields.Gravitation("force"), members={0, 1})
    assert env.curl_found([BIG, SMALL], [at("0"), at("6", "8")]) is None
    assert env.laws(masses=[BIG, SMALL], positions=[at("0"), at("6", "8")])["energy"][0]
    uniform = fields.UniformField(EARTH, "force")  # a constant field: no curl, exactly
    assert uniform.curl_at(at("6", "8"), [], [], EUCLIDEAN).radius == 0.0


def test_in_three_axes_the_field_has_no_divergence_in_empty_space_and_in_a_plane_it_has():
    # Gauss's law: div g = -4 pi G rho, zero where there is no mass; 13 m from 1e12 kg
    solid = Vector3(decimal("3", METRE), decimal("4", METRE), decimal("12", METRE))
    centre = Vector3(0.0 * METRE, 0.0 * METRE, 0.0 * METRE)
    for formulation in fields.FORMULATIONS:
        field = fields.Gravitation(formulation)
        spread = calculus.divergence(lambda p: field.field_at(p, [BIG], [centre], EUCLIDEAN), solid)
        assert agrees(spread, 0.0 * PER_S2) and spread.radius < 1e-5
    # in a plane the same inverse square: div (G M / r^2 toward the mass) = G M / r^3 > 0,
    # 0.066743 1/s^2 at 10 m; a 1 / r pull would have none
    field = fields.Gravitation("force")
    plane = calculus.divergence(
        lambda p: field.field_at(p, [BIG], [at("0")], EUCLIDEAN), at("6", "8")
    )
    assert agrees(plane, G * BIG / decimal("1000", METRE**3)) and plane.lower > 0.0


def orbit_run(metric, formulation, step="0.05", steps=400):
    """A 1 kg moon set circling a 1e12 kg planet 10 m out, both free, under Verlet."""
    # 10 m out at (6, 8), off the axes, where the taxicab distance has a slope
    speed = gravity.circular_speed(BIG, decimal("10", METRE))
    bodies = [
        Particle(x=at("0"), v=Vector2(0.0 * MS, 0.0 * MS), mass=BIG),
        Particle(x=at("6", "8"), v=Vector2(speed * -0.8, speed * 0.6), mass=SMALL),
    ]
    env = fields.Environment(metric)
    env.add("gravitation", fields.Gravitation(formulation), members={0, 1})
    world = world_module.World(bodies, env.law(), "velocity verlet")

    def spin():
        return sum(((b.x.cross(b.v * b.mass)).value for b in bodies), 0.0)

    start = (world.nominal_mechanical_energy().value, spin())
    for _ in range(steps):
        world.step(decimal(step, SECOND))
    return start, (world.nominal_mechanical_energy().value, spin())


def test_a_taxicab_orbit_keeps_what_its_formulation_promises_and_breaks_the_rest():
    # The taxicab potential has a kink on each axis, where its force jumps; Verlet keeps its
    # energy only as well as its step resolves the jumps, so this orbit is stepped finely:
    # 20 s at 5 ms keeps the energy to 0.2% while the angular momentum moves by 1.9%.
    (e0, l0), (e1, l1) = orbit_run(MANHATTAN, "potential", step="0.005", steps=4000)
    assert abs(e1 - e0) < 5e-3 * abs(e0) and abs(l1 - l0) > 1e-2 * abs(l0)
    (e0, l0), (e1, l1) = orbit_run(MANHATTAN, "force")  # 20 s at 50 ms: 51% of its energy gone
    assert abs(l1 - l0) < 1e-12 * abs(l0) and abs(e1 - e0) > 0.1 * abs(e0)
    (e0, l0), (e1, l1) = orbit_run(EUCLIDEAN, "potential")
    assert abs(e1 - e0) < 1e-3 * abs(e0) and abs(l1 - l0) < 1e-6 * abs(l0)


def test_every_field_assumption_names_code_that_cites_it():
    from physics.assumptions.tier5 import ASSUMPTIONS

    named = ("A5.11", "A5.12", "A5.13", "A5.19", "A5.20")
    fields_ones = [a for a in ASSUMPTIONS if a.id in named]
    assert len(fields_ones) == 5
    assert uncited_enforcers(fields_ones) == [] and missing_tests(fields_ones) == []
