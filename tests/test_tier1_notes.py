"""Tier 1's notes, docs/tier_notes/tier1.md, in Tier 0's form: the derivations
behind the tier, its literature by course, instructor and lecture, every
assumption it makes by id, every preset by name, what it deliberately leaves
out, where it departs from the spec and why, and the trigger to leave. An
assumption or preset added without its place in the notes fails the build."""

from registry_checks import ROOT
from simulation import presets, readings

NOTES = ROOT / "docs" / "tier_notes" / "tier1.md"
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


def test_the_notes_cite_tier_1s_literature_by_course_instructor_and_lecture():
    text = NOTES.read_text(encoding="utf-8")
    for citation in (
        "MIT 8.01", "Lewin", "Lecture 3", "Lecture 4", "Two New Sciences", "Fourth Day",
        "Proposition VIII", "Two Chief World Systems", "Shiffman", "The Nature of Code",
        "Mattuck", "Taylor", "Lagrange", "Jerison",
    ):  # fmt: skip
        assert citation in text, citation


def test_the_notes_state_every_tier_1_assumption_by_its_id():
    text = NOTES.read_text(encoding="utf-8")
    missing = [
        entry["id"]
        for entry in readings.assumptions_held()
        if entry["tier"] == 1 and f"**{entry['id']}**" not in text
    ]
    assert missing == []


def test_the_notes_name_every_tier_1_preset():
    text = NOTES.read_text(encoding="utf-8")
    tier1 = [preset for preset in presets.ALL if preset.tier == 1]
    assert tier1 and [preset.name for preset in tier1 if preset.name not in text] == []


def test_the_notes_name_the_trigger_test_and_it_exists():
    text = NOTES.read_text(encoding="utf-8")
    assert "tests/test_tier1_pushed_cart.py" in text
    assert (ROOT / "tests" / "test_tier1_pushed_cart.py").exists()
