"""Tier 7's notes, docs/tier_notes/tier7.md, a lesson in Tier 6's form: the story and
its derivations, then the reference material. Every assumption is stated by its id,
every preset is named and shown in the coverage table, the literature is cited by
source and lecture, and the trigger test is named and exists. An assumption or preset
added without its place in the notes fails the build."""

import re

from registry_checks import ROOT
from simulation import presets, readings

NOTES = ROOT / "docs" / "tier_notes" / "tier7.md"
SECTIONS = (
    "## Scope",
    "## The lesson",
    "### The separating axis test",
    "### The impulse at a point",
    "### The ranges a contact carries",
    "### The bounce, in the Earth's potential",
    "## The simulation",
    "## Assumptions",
    "## Measured and logged",
    "## Deliberately left out",
    "## Departures from the spec",
    "## The trigger to leave",
    "## Concepts and code",
    "## Literature",
)


def text():
    return NOTES.read_text(encoding="utf-8")


def test_the_notes_have_their_sections_in_order():
    places = [text().find(section) for section in SECTIONS]
    assert all(place >= 0 for place in places) and places == sorted(places)


def test_every_section_the_code_points_to_is_in_the_notes():
    pointed = set()
    for module in (ROOT / "engine" / "tier7_collision").glob("*.py"):
        pointed |= set(re.findall(r'"([A-Z][^"]+)"', module.read_text(encoding="utf-8")[:900]))
    headings = set(re.findall(r"^### (.+)$", text(), re.MULTILINE))
    named = {name for name in pointed if "tier7.md" not in name and name in headings}
    assert {"Which pairs to test", "The separating axis test", "The contact manifold",
            "The impulse at a point", "Several points at once", "A body that never moves",
            "The ranges a contact carries"} <= named  # fmt: skip
    assert "### The contact step" in text()


def test_the_notes_cite_tier_7s_literature_by_source_and_lecture():
    for citation in ("Catto", "GDC" if "GDC" in text() else "Game Developers Conference",
                     "box2d-lite", "Gregorius", "Souto", "MIT 8.01", "Lewin", "Lecture 16",
                     "Lecture 20", "Principia"):  # fmt: skip
        assert citation in text(), citation


def test_the_notes_state_every_tier_7_assumption_by_its_id():
    missing = [
        entry["id"]
        for entry in readings.assumptions_held()
        if entry["tier"] == 7 and f"**{entry['id']}**" not in text()
    ]
    assert missing == []


def test_the_notes_name_every_tier_7_preset_and_the_coverage_table_shows_each():
    tier7 = [preset for preset in presets.ALL if preset.tier == 7]
    assert tier7 and [preset.name for preset in tier7 if preset.name not in text()] == []
    table = text().split("### Every scenario, and the preset that shows it", 1)[1]
    table = table.split("\n## ", 1)[0]
    shown = set(re.findall(r"`([A-Z0-9_]+)`", table))
    assert shown == {preset.key for preset in tier7}


def test_the_notes_name_the_trigger_test_and_it_exists():
    assert "tests/test_tier7_stacking.py" in text()
    assert (ROOT / "tests" / "test_tier7_stacking.py").exists()
