"""Tier 1's notes, docs/notes/tier_notes/tier1.md, in Tier 0's form: a lesson, each
law with why it must be so, what breaks without it and where it holds, then the
reference: the derivations behind the tier, its literature by course,
instructor and lecture, every assumption it makes by id, every preset by name
and in the table of every scenario the tier can model, what it deliberately
leaves out, where it departs from the spec and why, and the trigger to leave.
An assumption or preset added without its place in the notes fails the build."""

import re

from registry_checks import ROOT
from simulation import presets
from simulation.observables import readings

NOTES = ROOT / "docs" / "notes" / "tier_notes" / "tier1.md"
SECTIONS = (
    "## 1. ",
    "## Reference",
    "### Scope",
    "### The mathematics",
    "### The physics",
    "### The simulation",
    "### Assumptions",
    "### Measured and logged",
    "### Deliberately left out",
    "### Departures from the spec",
    "### The trigger to leave",
    "### Concepts and code",
    "### Literature",
)


STORY = ("### Why it must be so", "### What breaks without it", "### Where it holds")


def test_the_lesson_gives_each_law_its_reason_its_failure_and_its_domain_before_the_reference():
    text = NOTES.read_text(encoding="utf-8")
    lesson = text.split("## Reference", 1)[0]
    assert all(part in lesson for part in STORY)


def test_the_notes_have_their_sections_in_order():
    text = NOTES.read_text(encoding="utf-8")
    places = [text.find(section) for section in SECTIONS]
    assert all(place >= 0 for place in places) and places == sorted(places)


def test_the_notes_cite_tier_1s_literature_by_course_instructor_and_lecture():
    text = " ".join(NOTES.read_text(encoding="utf-8").split())
    for citation in (
        "MIT 8.01", "Lewin", "Lecture 3", "Lecture 4", "Two New Sciences", "Third Day",
        "Theorem VI, Proposition VI", "Fourth Day", "Proposition VIII",
        "Two Chief World Systems", "Shiffman", "The Nature of Code",
        "Mattuck", "Taylor", "Lagrange", "Jerison",
    ):  # fmt: skip
        assert citation in text, citation


def test_the_notes_state_every_tier_1_assumption_by_its_id():
    text = NOTES.read_text(encoding="utf-8")
    missing = [
        entry["id"]
        for entry in readings.assumptions_held()
        if entry["tier"] == 1 and f"| {entry['id']} |" not in text
    ]
    assert missing == []


def test_the_notes_name_every_tier_1_preset():
    text = NOTES.read_text(encoding="utf-8")
    tier1 = [preset for preset in presets.ALL if preset.tier == 1]
    assert tier1 and [preset.name for preset in tier1 if preset.name not in text] == []


def test_every_tier_1_preset_appears_in_the_table_of_every_scenario():
    text = NOTES.read_text(encoding="utf-8")
    heading = "### Every scenario, and the preset that shows it"
    assert heading in text
    table = text.split(heading, 1)[1].split("\n#", 1)[0]
    rows = [line for line in table.splitlines() if line.startswith("|")]
    linked = {key for row in rows for key in re.findall(r"\]\(preset:([A-Z0-9_]+)\)", row)}
    tier1 = {preset.key for preset in presets.ALL if preset.tier == 1}
    assert tier1 and sorted(tier1 - linked) == [] and sorted(linked - tier1) == []


def test_the_notes_name_the_trigger_test_and_it_exists():
    text = NOTES.read_text(encoding="utf-8")
    assert "tests/test_tier1_pushed_cart.py" in text
    assert (ROOT / "tests" / "test_tier1_pushed_cart.py").exists()
