"""Tier 14a: every assumption the waves of matter bring is stated, enforced in code that cites
it, and checked by a test that exists; its ids rise in one sequence and none is used twice."""

import re

from registry_checks import missing_tests, uncited_enforcers

from physics.assumptions.tier0 import ASSUMPTIONS as TIER0
from physics.assumptions.tier1 import ASSUMPTIONS as TIER1
from physics.assumptions.tier2 import ASSUMPTIONS as TIER2
from physics.assumptions.tier3 import ASSUMPTIONS as TIER3
from physics.assumptions.tier4 import ASSUMPTIONS as TIER4
from physics.assumptions.tier5 import ASSUMPTIONS as TIER5
from physics.assumptions.tier13b import ASSUMPTIONS as TIER13B
from physics.assumptions.tier14a import ASSUMPTIONS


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
