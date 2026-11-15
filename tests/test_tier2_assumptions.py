"""Tier 2: every assumption dynamics brings is stated, enforced in code, and checked.

The registry is held to the code by Tier 0's checks: each entry names code that cites
it back and tests that exist. Tier 0's and Tier 1's assumptions still hold, and no id is
used twice.
"""

from registry_checks import missing_tests, uncited_enforcers, unexplained

from physics.assumptions.tier0 import ASSUMPTIONS as TIER0
from physics.assumptions.tier1 import ASSUMPTIONS as TIER1
from physics.assumptions.tier2 import ASSUMPTIONS


def test_every_tier_2_assumption_names_code_that_cites_it_and_tests_that_exist():
    assert uncited_enforcers(ASSUMPTIONS) == []
    assert missing_tests(ASSUMPTIONS) == []
    for assumption in ASSUMPTIONS:
        assert assumption.title and assumption.statement.endswith(".")


def test_the_spec_entry_that_first_needs_a_mass_is_here_and_no_id_is_used_twice():
    ids = [assumption.id for assumption in ASSUMPTIONS]
    # A5.1, action at a distance, is gravitation's (Tier 5)
    assert "A2.1" in ids and "A5.1" not in ids
    everything = ids + [a.id for a in TIER0] + [a.id for a in TIER1]
    assert len(everything) == len(set(everything))


# Tier 2 entries an audit sprint still settles: A2.4's raise names its id only after the D9
# sprint (`enforce` on each refusal), which waits on creative_mode.md C1 and C2.
PENDING = ("A2.4",)


def test_every_tier_2_entry_says_where_its_check_is_or_why_none_is_possible():
    # audit section 5, Sprint 7 (D10): each gap entry names the line that holds it, or
    # "No line can check it" and the reason.
    assert unexplained(ASSUMPTIONS, pending=PENDING) == []
