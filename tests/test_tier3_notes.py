"""Tier 3's notes, docs/tier_notes/tier3.md, in Tier 1's form: the derivations
behind the tier, its literature by course, instructor and lecture, every
assumption it makes by id, every preset by name, every preset in the coverage
table, and the trigger to leave. An assumption or preset added without its
place in the notes fails the build."""

import re

from registry_checks import ROOT
from simulation import presets, readings

NOTES = ROOT / "docs" / "tier_notes" / "tier3.md"
SECTIONS = (
    "## Scope",
    "## The mathematics",
    "## The physics",
    "## The simulation",
    "## Assumptions",
    "## Measured and logged",
    "## Deliberately left out",
    "## Departures from the spec",
    "## The trigger to leave",
    "## Literature",
)


def test_the_notes_have_their_sections_in_order():
    text = NOTES.read_text(encoding="utf-8")
    places = [text.find(section) for section in SECTIONS]
    assert all(place >= 0 for place in places) and places == sorted(places)


def test_the_notes_cite_tier_3s_literature_by_course_instructor_and_lecture():
    text = NOTES.read_text(encoding="utf-8")
    for citation in ("MIT 8.01", "Lewin", "Lecture 11", "Lecture 10", "Mattuck", "Lecture 2"):
        assert citation in text, citation


def test_the_notes_state_every_tier_3_assumption_by_its_id():
    text = NOTES.read_text(encoding="utf-8")
    missing = [
        entry["id"]
        for entry in readings.assumptions_held()
        if entry["tier"] == 3 and f"| {entry['id']} |" not in text
    ]
    assert missing == []


def test_the_notes_name_every_tier_3_preset_and_the_coverage_table_shows_each():
    text = NOTES.read_text(encoding="utf-8")
    tier3 = [preset for preset in presets.ALL if preset.tier == 3]
    assert tier3 and [preset.name for preset in tier3 if preset.name not in text] == []
    table = text.split("### Every scenario, and the preset that shows it", 1)[1]
    table = table.split("\n## ", 1)[0]
    shown = set(re.findall(r"`([A-Z0-9_]+)`", table))
    assert shown == {preset.key for preset in tier3}


def test_the_notes_name_the_trigger_test_and_it_exists():
    text = NOTES.read_text(encoding="utf-8")
    assert "tests/test_tier3_energy_drift.py" in text
    assert (ROOT / "tests" / "test_tier3_energy_drift.py").exists()
