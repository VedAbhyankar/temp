"""Tier 1: every assumption vectors bring is stated, enforced in code, and checked.

The registry is held to the code by Tier 0's checks: each entry names code that cites
it back and tests that exist. Tier 0's assumptions still hold, and no id is used twice.
"""

import re
from pathlib import Path

from registry_checks import missing_tests, uncited_enforcers

from physics.assumptions.tier0 import ASSUMPTIONS as TIER0
from physics.assumptions.tier1 import ASSUMPTIONS


def test_every_tier_1_assumption_names_code_that_cites_it_and_tests_that_exist():
    assert uncited_enforcers(ASSUMPTIONS) == []
    assert missing_tests(ASSUMPTIONS) == []
    for assumption in ASSUMPTIONS:
        assert assumption.title and assumption.statement.endswith(".")


def test_the_spec_entries_that_first_hold_at_tier_1_are_here_and_no_id_is_used_twice():
    ids = [assumption.id for assumption in ASSUMPTIONS]
    assert {"A1.1", "A1.2", "A1.3"} <= set(ids)
    assert not {"A5.1", "A2.1"} & set(ids)  # gravitation's (Tier 5) and mass's (Tier 2)
    everything = ids + [assumption.id for assumption in TIER0]
    assert len(everything) == len(set(everything))


def test_the_metric_measures_space_within_one_frame_and_spacetimes_interval_is_tier_13bs():
    [metric] = [assumption for assumption in ASSUMPTIONS if assumption.id == "A1.3"]
    assert "within one frame" in metric.statement and "Tier 13b" in metric.statement


def test_every_a1_n_cited_in_engine_is_registered():
    """Scan engine/ for all A1.n citations and verify each is registered."""
    # Get all registered A1.n ids
    registered = {assumption.id for assumption in ASSUMPTIONS}

    # Scan all Python files in engine/ for A1.n patterns
    root = Path(__file__).resolve().parent.parent
    cited = set()
    for python_file in [*(root / "mathematics").rglob("*.py"), *(root / "physics").rglob("*.py")]:
        content = python_file.read_text(encoding="utf-8")
        # Find all A1.\d+ patterns: word boundaries defined by [A-Za-z0-9._]
        matches = re.findall(r"(?<![A-Za-z0-9._])A1\.\d+(?![A-Za-z0-9._])", content)
        cited.update(matches)

    # All cited assumptions must be registered
    unregistered = cited - registered
    assert unregistered == set(), (
        f"The following assumptions are cited in engine/ but not registered: {sorted(unregistered)}"
    )
