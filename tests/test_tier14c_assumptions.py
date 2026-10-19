"""Tier 14c: the spin-one-half assumption A14c.1 is stated, enforced where it is claimed, checked,
and refused where it is broken.

The registry is held to the code by the same checks as Tier 1's: each entry names code that cites
it back and tests that exist.
"""

import pytest
from registry_checks import missing_tests, uncited_enforcers

from engine.tier0_kinematics_scalar.quantity import Quantity
from engine.tier1_vectors.vector import Vector2, Vector3
from engine.tier14c_spin.assumptions import ASSUMPTIONS
from engine.tier14c_spin.pauli import AXIS_Z, along
from engine.tier14c_spin.spinor import Spinor


def test_every_tier_14c_assumption_names_code_that_cites_it_and_tests_that_exist():
    assert uncited_enforcers(ASSUMPTIONS) == []
    assert missing_tests(ASSUMPTIONS) == []
    for assumption in ASSUMPTIONS:
        assert assumption.title and assumption.statement.endswith(".")


def test_the_tier_14c_assumptions_are_a14c1_and_a14c2_and_no_id_is_used_twice():
    assert [assumption.id for assumption in ASSUMPTIONS] == ["A14c.1", "A14c.2", "A14c.3", "A14c.4", "A14c.5"]


def test_a_state_of_norm_two_is_refused():
    with pytest.raises(ValueError, match="A14c.1"):
        Spinor(1.0, 1.0)


def test_a_direction_that_is_not_a_unit_vector_is_refused():
    stretched = Vector3(Quantity(0.0), Quantity(0.0), Quantity(2.0))
    with pytest.raises(ValueError, match="A14c.1"):
        along(stretched)


def test_a_direction_in_two_axes_is_refused():
    flat = Vector2(Quantity(1.0), Quantity(0.0))
    with pytest.raises(ValueError, match="A14c.1"):
        along(flat)


def test_the_pauli_operator_along_z_is_sigma_z():
    assert along(AXIS_Z) == ((1 + 0j, 0j), (0j, -1 + 0j))
