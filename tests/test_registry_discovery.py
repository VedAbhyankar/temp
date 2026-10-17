"""The assumption registries are discovered per tier, each declared in its own file (owner item 111, consolidation section 4).

(a) A tier package that no shared file names is found by assumptions_held() when it is put on sys.path: a new tier
    adds only its own files.
(b) assumptions_held() holds the same assumptions as main's hand-kept list did, as a snapshot in
    tests/fixtures/assumptions_held_on_main.json: the same ids, tiers, layers and titles, and within each tier and
    layer the same order.
"""

import json
import sys
from collections import Counter
from pathlib import Path

import pytest

from simulation.readings import assumptions_held

FIXTURE = Path(__file__).resolve().parent / "fixtures" / "assumptions_held_on_main.json"

FAKE_ASSUMPTIONS = '''
from engine.tier0_kinematics_scalar.assumptions import Assumption

ASSUMPTIONS = (
    Assumption("A99.1", "A fake tier's assumption", "found by discovery alone",
               ["engine.tier99_fake"], ["tests/test_registry_discovery.py::test_fake"]),
)
TIER = 99
LAYER = "engine"
'''


@pytest.fixture
def fake_tier(tmp_path):
    package = tmp_path / "tier99_fake"
    package.mkdir()
    (package / "__init__.py").write_text("", encoding="utf-8")
    (package / "assumptions.py").write_text(FAKE_ASSUMPTIONS, encoding="utf-8")
    sys.path.insert(0, str(tmp_path))
    try:
        yield package
    finally:
        sys.path.remove(str(tmp_path))
        for name in [m for m in sys.modules if m == "tier99_fake" or m.startswith("tier99_fake.")]:
            del sys.modules[name]


def test_a_new_tier_package_on_the_path_is_found_by_assumptions_held_alone(fake_tier):
    found = [e for e in assumptions_held() if e["id"] == "A99.1"]
    assert len(found) == 1, "the new tier's assumption is not discovered"
    assert found[0]["tier"] == 99 and found[0]["layer"] == "engine"
    assert found[0]["title"] == "A fake tier's assumption"


def test_the_discovered_assumptions_are_main_s_assumptions_in_the_same_order_within_each_tier():
    snapshot = json.loads(FIXTURE.read_text(encoding="utf-8"))
    now = [[e["id"], e["tier"], e["layer"], e["title"]] for e in assumptions_held()]
    assert Counter(map(tuple, now)) == Counter(map(tuple, snapshot)), "the set of assumptions differs"

    def per_group(rows):
        groups = {}
        for row in rows:
            groups.setdefault((row[2], row[1]), []).append(row)
        return groups

    before, after = per_group(snapshot), per_group(now)
    assert before.keys() == after.keys()
    for key in before:
        assert after[key] == before[key], f"the order within {key} differs from main"
