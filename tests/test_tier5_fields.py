"""The environment at Tier 5: fields that act on the bodies registered to them,
in a space whose metric is chosen, each field formulated as a force or as a
potential.

A uniform field gives each member m g in either formulation. Gravitation pulls a
1 kg body 10 m from a 1e12 kg one with G M m / r^2 = 0.667 N toward it: in
Euclidean space the force law and the gradient of -G M m / r agree. In taxicab
space they part. The gradient of -G M m / (|dx| + |dy|) points along (1, 1),
off the line between the bodies; the force law still points along the line.
So the potential formulation keeps energy and breaks angular momentum, and the
force formulation keeps angular momentum and breaks energy, as the environment's
laws say, and as a run of an orbit shows.
"""

import pytest

from engine.tier0_kinematics_scalar.quantity import (
    METRE,
    METRE_PER_SECOND,
    METRE_PER_SECOND_SQUARED,
    SECOND,
    agrees,
    decimal,
)
from engine.tier1_vectors.metric import EUCLIDEAN, MANHATTAN
from engine.tier1_vectors.vector import Vector2
from engine.tier1_vectors.vector import agrees as vectors_agree
from engine.tier2_dynamics.particle import Particle
from engine.tier2_dynamics.units import KILOGRAM, NEWTON
from engine.tier5_gravitation import fields, gravity, integrators
from registry_checks import missing_tests, uncited_enforcers

MS, MS2 = METRE_PER_SECOND, METRE_PER_SECOND_SQUARED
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
    assert agrees(by_gradient[0], by_gradient[1])  # along (1, 1): off the line (6, 8)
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
    world = integrators.World(bodies, env.law(), "velocity verlet")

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
    from engine.tier5_gravitation.assumptions import ASSUMPTIONS

    fields_ones = [a for a in ASSUMPTIONS if a.id in ("A5.11", "A5.12", "A5.13")]
    assert len(fields_ones) == 3
    assert uncited_enforcers(fields_ones) == [] and missing_tests(fields_ones) == []
