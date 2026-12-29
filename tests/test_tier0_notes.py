"""Tier 0's notes, docs/notes/tier_notes/tier0.md, a lesson and then its reference, kept in step with the code.

The notes fail here when a section is missing, a source of the literature is uncited,
or an assumption or a preset has no place in them.
"""

from registry_checks import ROOT
from simulation import presets
from simulation.observables import readings

NOTES = ROOT / "docs" / "notes" / "tier_notes" / "tier0.md"
SECTIONS = (
    "## 1. ",
    "## Reference",
    "### Scope",
    "### The mathematics",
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


def test_the_notes_cite_tier_0s_literature_by_course_instructor_and_lecture():
    text = NOTES.read_text(encoding="utf-8")
    for citation in (
        "MIT 8.01", "Lewin", "Lecture 1", "Lecture 2", "MIT 18.01", "Jerison",
        "MIT 18.03", "Mattuck", "Two New Sciences", "Dekker", "Knuth", "IEEE 754",
    ):  # fmt: skip
        assert citation in text, citation


def test_the_notes_state_every_assumption_by_its_id():
    text = NOTES.read_text(encoding="utf-8")
    missing = [
        entry["id"]
        for entry in readings.assumptions_held()
        if entry["tier"] == 0 and f"| {entry['id']} |" not in text
    ]
    assert missing == []


def test_the_notes_name_every_preset():
    text = NOTES.read_text(encoding="utf-8")
    tier0 = [preset for preset in presets.ALL if preset.tier == 0]
    assert [preset.name for preset in tier0 if preset.name not in text] == []
