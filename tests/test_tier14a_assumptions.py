"""Tier 14a: every assumption the waves of matter bring is stated, enforced in code that cites
it, and checked by a test that exists; its ids rise in one sequence and none is used twice."""

import re

from registry_checks import missing_tests, uncited_enforcers

from engine.tier0_kinematics_scalar.assumptions import ASSUMPTIONS as TIER0
from engine.tier1_vectors.assumptions import ASSUMPTIONS as TIER1
from engine.tier2_dynamics.assumptions import ASSUMPTIONS as TIER2
from engine.tier3_energy.assumptions import ASSUMPTIONS as TIER3
from engine.tier4_momentum.assumptions import ASSUMPTIONS as TIER4
from engine.tier5_gravitation.assumptions import ASSUMPTIONS as TIER5
from engine.tier13b_relativity.assumptions import ASSUMPTIONS as TIER13B
from engine.tier14a_waves_of_matter.assumptions import ASSUMPTIONS


def test_every_tier_14a_assumption_names_code_that_cites_it_and_tests_that_exist():
    assert uncited_enforcers(ASSUMPTIONS) == []
    assert missing_tests(ASSUMPTIONS) == []
    for assumption in ASSUMPTIONS:
        assert assumption.title and assumption.statement.endswith(".")


def test_the_ids_rise_in_one_sequence_and_none_is_used_twice():
    ids = [a.id for a in ASSUMPTIONS]
    numbers = [re.fullmatch(r"A14a\.(\d+)", i) for i in ids]
    assert all(numbers)
    assert [int(m.group(1)) for m in numbers] == sorted({int(m.group(1)) for m in numbers})
    everything = ids + [
        a.id for tier in (TIER0, TIER1, TIER2, TIER3, TIER4, TIER5, TIER13B) for a in tier
    ]
    assert len(everything) == len(set(everything))
