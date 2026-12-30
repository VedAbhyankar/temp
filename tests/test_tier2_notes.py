"""Tier 2's notes, docs/notes/tier_notes/tier2.md, as a chapter in Tier 1's form: a lesson
in which each law is earned, with why it must be so, what breaks without it and
where it holds, then the reference: the derivations behind the tier, its
literature by course, instructor and lecture, every assumption it makes by id,
every preset by name and in the table of every scenario, what it deliberately
leaves out, where it departs from the spec and why, and the trigger to leave.
Each figure and applet the chapter places is defined in the book's files for
Tier 2. An assumption or preset added without its place in the notes fails the
build."""

import re

from registry_checks import ROOT
from simulation import presets
from simulation.observables import readings
from viz.chrome.latex_text import convert

NOTES = ROOT / "docs" / "notes" / "tier_notes" / "tier2.md"
FIGURES = ROOT / "tools" / "book_figures" / "tier2.py"
APPLETS = ROOT / "docs" / "book" / "applets" / "tier2.js"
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
COVERAGE = "#### Every scenario, and the preset that shows it"
STORY = ("### Why it must be so", "### What breaks without it", "### Where it holds")


def text():
    return NOTES.read_text(encoding="utf-8")


def lesson():
    return text().split("## Reference", 1)[0]


def tier2():
    return [p for p in presets.ALL if p.tier == 2 or p.key == "DIRECTIONAL_INERTIA"]  # its program stands on Tier 5 (the integrator), the notes of Tier 2 show it


def test_the_notes_open_on_the_tier_and_have_their_sections_in_order():
    notes = text()
    assert notes.splitlines()[0] == "# Tier 2: Newtonian dynamics (F = ma)"
    places = [notes.find(section) for section in SECTIONS]
    assert all(place >= 0 for place in places) and places == sorted(places)
    simulation, assumptions = notes.find("### The simulation"), notes.find("### Assumptions")
    assert simulation < notes.find(COVERAGE) < assumptions


def test_the_lesson_gives_each_law_its_reason_its_failure_and_its_domain_before_the_reference():
    told = lesson()
    assert all(part in told for part in STORY)
    for law in ("The first law", "The second law", "The third law", "The mass that weighs"):
        assert law in told, law


def test_the_lesson_says_the_third_law_is_made_by_construction_and_not_registered():
    told = " ".join(lesson().split())
    assert "by construction" in told and "did not register it as a law" in told
    assert "A2.18" in told and "Re-openings" in told  # registered since the re-opening
    for where in ("A2.15", "Tier 4's collisions", "Tier 5's gravitation", "Tier 7's contact"):
        assert where in told, where


def test_the_lesson_names_each_idealisation_with_its_limit_and_finite_propagation():
    told = " ".join(lesson().split())
    for limit in (
        "inertial frame", "speeds far below", "A7.21", "Tier 9's falling slinky", "Laplace",
        "GW170817", "Tier 11c", "2h/R", "tidal",
    ):  # fmt: skip
        assert limit in told, limit


def test_the_lesson_sets_its_predictions_beside_real_measurements():
    told = lesson()
    for measured in ("Apollo 15", "Book III, Proposition VI", "MICROSCOPE", "agrees"):
        assert measured in told, measured


def test_every_figure_and_applet_the_chapter_places_is_defined_for_tier_2():
    notes = text()
    figures = re.findall(r"\{\{svg:tier2\.(\w+)\}\}", notes)
    applets = re.findall(r"\{\{applet:(tier2\.\w+)\}\}", notes)
    assert len(figures) >= 4 and len(applets) >= 2
    drawn = FIGURES.read_text(encoding="utf-8")
    assert all(re.search(rf"^def {name}\(\):", drawn, re.M) for name in figures), figures
    defined = APPLETS.read_text(encoding="utf-8")
    assert all(f'kit.define("{name}"' in defined for name in applets), applets
    for label in re.findall(r"\{\{ref:fig:([\w-]+)\}\}", notes):
        assert f"::: figure {label}\n" in notes, label


def test_the_notes_cite_tier_2s_literature_by_course_instructor_and_lecture():
    notes = " ".join(text().split())
    for citation in (
        "MIT 8.01", "Lewin", "Lecture 6", "Newton's First, Second, and Third Laws", "Lecture 7",
        "Weight, Perceived Gravity, and Weightlessness", "Lecture 8", "Frictional Forces",
        "Lecture 9", "Review of Lectures 1 through 5", "archive.org/details/MIT8.01F99",
        "Principia", "Motte", "Law I", "Law II", "Law III", "Corollary I", "Corollary IV",
        "Definition I", "Shiffman", "The Nature of Code", "Chapter 2", "SI Brochure",
        "Planck constant", "Moon Fact Sheet", "Mattuck", "Mach", "Lange", "Einstein",
        "NASA SP-289", "Touboul", "Laplace", "Abbott",
    ):  # fmt: skip
        assert citation in notes, citation


def test_the_notes_state_every_tier_2_assumption_by_its_id_with_its_registered_statement():
    notes = text()
    held = [entry for entry in readings.assumptions_held() if entry["tier"] == 2]
    assert {f"A2.{n}" for n in range(1, 18)} <= {entry["id"] for entry in held}
    for entry in held:
        assert f"| {entry['id']} |" in notes, entry["id"]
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
    shown = set(re.findall(r"\]\(preset:([A-Z0-9_]+)\)", table))
    assert shown == {preset.key for preset in tier2()}
    rows = [line for line in table.splitlines() if line.startswith("| ")][1:]
    assert len(rows) >= len(tier2())


def test_the_notes_name_the_trigger_test_and_it_exists():
    notes = text()
    assert "tests/test_tier2_billiards.py" in notes
    assert (ROOT / "tests" / "test_tier2_billiards.py").exists()


def test_the_notes_say_what_is_left_out_and_which_tier_brings_it():
    left_out = " ".join(text().split("### Deliberately left out", 1)[1].split("### Departures", 1)[0].split())
    for item in (
        "normal force", "Inclines", "friction", "tension", "Drag", "collisions",
        "Gravitation between bodies", "centripetal", "Springs", "Energy", "momentum",
        "changes mid-run", "Tiers 7 and 8", "Tier 8", "Tiers 4 and 7", "Tier 5", "Tier 9",
        "Tiers 3 and 4", "Tier 13b",
    ):  # fmt: skip
        assert item in left_out, item


def test_the_reference_derives_in_full_what_the_lesson_quotes():
    reference = convert(text()).split("## Reference", 1)[1]
    for derivation in (
        "#### The centre of mass of many bodies", "#### Mass ratios along a chain",
        "#### A pendulum measures the ratio of the two masses", "#### The tides in a falling cab",
        "#### Frames that accelerate, and the turning Earth", "ω²R = 0.0339 m/s²",
        "⅓ ω g t³", "#### The speed of gravity, bounded", "6.5 × 10⁻¹⁶", "3.1 × 10⁻¹⁵",
    ):  # fmt: skip
        assert derivation in reference, derivation
