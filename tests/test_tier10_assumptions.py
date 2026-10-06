"""Tier 10 - every assumption analytical mechanics brings is stated, enforced in code that
cites it, and checked, and no id is used twice."""

import math

import pytest
from registry_checks import missing_tests, numbered, uncited_enforcers

from engine.tier0_kinematics_scalar.quantity import DIMENSIONLESS, SECOND, Quantity
from engine.tier0_kinematics_scalar.assumptions import ASSUMPTIONS as TIER0
from engine.tier1_vectors.assumptions import ASSUMPTIONS as TIER1
from engine.tier2_dynamics.assumptions import ASSUMPTIONS as TIER2
from engine.tier3_energy.assumptions import ASSUMPTIONS as TIER3
from engine.tier4_momentum.assumptions import ASSUMPTIONS as TIER4
from engine.tier5_gravitation.assumptions import ASSUMPTIONS as TIER5
from engine.tier10_analytical import catalog
from engine.tier10_analytical.assumptions import ASSUMPTIONS
from engine.tier10_analytical.lagrangian import LagrangianSystem
from engine.tier10_analytical.linear import SingularMassError


def test_every_tier_10_assumption_names_code_that_cites_it_and_tests_that_exist():
    assert uncited_enforcers(ASSUMPTIONS) == []
    assert missing_tests(ASSUMPTIONS) == []
    for assumption in ASSUMPTIONS:
        assert assumption.title and assumption.statement.endswith(".")


def test_the_ids_rise_in_one_sequence_and_none_is_used_twice():
    ids = [a.id for a in ASSUMPTIONS]
    assert numbered(ids, "10")
    everything = ids + [a.id for tier in (TIER0, TIER1, TIER2, TIER3, TIER4, TIER5) for a in tier]
    assert len(everything) == len(set(everything))


def test_a_system_with_no_kinetic_energy_or_a_sign_other_than_one_is_refused():
    pendulum = catalog.pendulum()
    with pytest.raises(ValueError, match="A10.1"):
        LagrangianSystem(pendulum.coordinates, pendulum.parameters, pendulum.potential)
    with pytest.raises(ValueError, match="T - U"):
        LagrangianSystem(pendulum.coordinates, pendulum.parameters, pendulum.potential,
                         places=pendulum.places_of, masses=("mass",), sign=0)  # fmt: skip
    flipped = LagrangianSystem(pendulum.coordinates, pendulum.parameters, pendulum.potential,
                               places=pendulum.places_of, masses=("mass",), sign=-1)  # fmt: skip
    assert flipped.what_if and not pendulum.what_if


def test_a_bead_at_the_cycloids_cusp_has_no_mass_to_move_and_is_refused():
    bead = catalog.bead_on_cycloid()
    cusp = Quantity(math.pi, DIMENSIONLESS, 1e-15)  # a range that holds pi
    with pytest.raises(SingularMassError, match="A10.3"):
        bead.accelerations([cusp], [0.0 * (DIMENSIONLESS / SECOND)], 0.0 * SECOND)
    assert len(bead.accelerations([math.pi - 0.01], [0.0], 0.0)) == 1


def test_a_potential_that_reads_the_velocities_is_refused():
    pendulum = catalog.pendulum()

    def drag_like(q, q_dot, t, p):
        return 0.0

    with pytest.raises(TypeError, match="A10.15"):
        LagrangianSystem(pendulum.coordinates, pendulum.parameters, drag_like,
                         places=pendulum.places_of, masses=("mass",))  # fmt: skip
