"""Tier 2's notes, docs/tier_notes/tier2.md, in the earlier tiers' form: the
derivations behind the tier, its literature by course, instructor and lecture,
every assumption it makes by id, every preset by name, a table giving each
scenario the tier covers its preset, what it deliberately leaves out, where it
departs from the spec and why, and the trigger to leave. An assumption or
preset added without its place in the notes fails the build."""

import re

from registry_checks import ROOT
from simulation import presets, readings

NOTES = ROOT / "docs" / "tier_notes" / "tier2.md"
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
COVERAGE = "### Every scenario, and the preset that shows it"


def text():
    return NOTES.read_text(encoding="utf-8")


def tier2():
    return [preset for preset in presets.ALL if preset.tier == 2]


def test_the_notes_open_on_the_tier_and_have_their_sections_in_order():
    notes = text()
    assert notes.splitlines()[0] == "# Tier 2: Newtonian dynamics (F = ma)"
    places = [notes.find(section) for section in SECTIONS]
    assert all(place >= 0 for place in places) and places == sorted(places)
    simulation, assumptions = notes.find("## The simulation"), notes.find("## Assumptions")
    assert simulation < notes.find(COVERAGE) < assumptions


def test_the_notes_cite_tier_2s_literature_by_course_instructor_and_lecture():
    notes = text()
    for citation in (
        "MIT 8.01", "Lewin", "Lecture 6", "Newton's First, Second, and Third Laws", "Lecture 7",
        "Weight, Perceived Gravity, and Weightlessness", "Lecture 8", "Frictional Forces",
        "Lecture 9", "Review of Lectures 1 through 5", "archive.org/details/MIT8.01F99",
        "Principia", "Motte", "Law I", "Law II", "Law III", "Corollary I", "Definition I",
        "Shiffman", "The Nature of Code", "Chapter 2", "SI Brochure", "Planck constant",
        "Moon Fact Sheet", "Mattuck",
    ):  # fmt: skip
        assert citation in notes, citation


def test_the_notes_state_every_tier_2_assumption_by_its_id_with_its_registered_statement():
    notes = text()
    held = [entry for entry in readings.assumptions_held() if entry["tier"] == 2]
    assert {entry["id"] for entry in held} >= {"A9", *(f"T2.{n}" for n in range(1, 9))}
    assert {f"S2.{n}" for n in range(1, 8)} <= {entry["id"] for entry in held}
    for entry in held:
        assert f"**{entry['id']}**" in notes, entry["id"]
        assert entry["statement"] in notes, entry["id"]


def test_the_notes_name_every_tier_2_preset_and_link_it():
    notes = text()
    assert tier2()
    for preset in tier2():
        assert f"[{preset.name}](preset:{preset.key})" in notes, preset.key


def test_every_tier_2_preset_shows_a_scenario_in_the_coverage_table():
    notes = text()
    start = notes.find(COVERAGE)
    table = notes[start : notes.find("\n#", start + len(COVERAGE))]
    shown = set(re.findall(r"`([A-Z0-9_]+)`", table))
    assert shown == {preset.key for preset in tier2()}
    rows = [line for line in table.splitlines() if line.startswith("| ")][1:]
    assert len(rows) >= len(tier2())


def test_the_notes_name_the_trigger_test_and_it_exists():
    notes = text()
    assert "tests/test_tier2_billiards.py" in notes
    assert (ROOT / "tests" / "test_tier2_billiards.py").exists()


def test_the_notes_say_what_is_left_out_and_which_tier_brings_it():
    left_out = text().split("## Deliberately left out", 1)[1].split("## Departures", 1)[0]
    for item in (
        "normal force", "Inclines", "friction", "tension", "Drag", "collisions",
        "Gravitation between bodies", "centripetal", "Springs", "Energy", "momentum",
        "changes mid-run", "Tiers 7 and 8", "Tier 8", "Tiers 4 and 7", "Tier 5", "Tier 9",
        "Tiers 3 and 4", "Tier 13b",
    ):  # fmt: skip
        assert item in left_out, item
