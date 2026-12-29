"""Tier 3's notes, docs/notes/tier_notes/tier3.md, as a lesson in Tier 2's form: the
work-energy theorem earned from the second law, potential energy from work that depends
on the ends of a path alone, and the conservation of energy from the symmetry of the
laws in time, each with why it must be so, what breaks without it and where it holds;
then the reference: the derivations behind the tier, its literature by course,
instructor and lecture, every assumption it makes by id, every preset by name and in
the table of every scenario, what it deliberately leaves out, where it departs from the
spec and why, and the trigger to leave. Each figure and applet the lesson places is
defined in the files for Tier 3. An assumption or preset added without its place in
the notes fails the build."""

import re

from registry_checks import ROOT
from simulation import presets
from simulation.observables import readings
from viz.chrome.latex_text import convert

NOTES = ROOT / "docs" / "notes" / "tier_notes" / "tier3.md"
FIGURES = ROOT / "tools" / "book_figures" / "tier3.py"
APPLETS = ROOT / "docs" / "book" / "applets" / "tier3.js"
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
    return convert(text()).split("## Reference", 1)[0]


def tier3():
    return [p for p in presets.ALL if p.tier == 3 or p.key == "JOULES_PADDLE"]  # its program stands on Tier 9 (the drag row), the notes of Tier 3 show it


def test_the_notes_open_on_the_tier_and_have_their_sections_in_order():
    notes = text()
    assert notes.splitlines()[0] == "# Tier 3: work, energy and power"
    places = [notes.find(section) for section in SECTIONS]
    assert all(place >= 0 for place in places) and places == sorted(places)
    simulation, assumptions = notes.find("### The simulation"), notes.find("### Assumptions")
    assert simulation < notes.find(COVERAGE) < assumptions


def test_the_lesson_earns_each_law_with_its_reason_its_failure_and_its_domain():
    told = lesson()
    assert all(part in told for part in STORY)
    for law in ("The work–energy theorem", "Potential energy", "Energy is kept because the laws"):
        assert law in told, law


def test_the_lesson_derives_energy_from_the_symmetry_in_time_and_breaks_it_in_the_sandbox():
    told = lesson()
    for claim in (
        "Noether", "dE/dt", "∂U/∂t", "PULL_SWITCHED_ON_MID_FLIGHT", "17.2164 m/s",
        "98.2021 J", "Laws table", "when the environment changed", "Energy graph",
    ):  # fmt: skip
        assert claim in told, claim


def test_the_lesson_names_each_idealisation_with_its_limit_and_finite_propagation():
    told = lesson()
    for limit in (
        "inertial frame", "speeds far below c", "h/R", "set_planet(\"earth\")", "A5", "A2.15",
        "speed of light", "GW170817", "gravitational waves", "Tier 11c", "Tier 12",
        "Tier 13b", "friction", "symplectic",
    ):  # fmt: skip
        assert limit in told, limit


def test_every_figure_and_applet_the_lesson_places_is_defined_for_tier_3():
    notes = text()
    figures = re.findall(r"\{\{svg:tier3\.(\w+)\}\}", notes)
    applets = re.findall(r"\{\{applet:(tier3\.\w+)\}\}", notes)
    assert len(figures) >= 4 and len(applets) >= 2
    drawn = FIGURES.read_text(encoding="utf-8")
    assert all(re.search(rf"^def {name}\(\):", drawn, re.M) for name in figures), figures
    defined = APPLETS.read_text(encoding="utf-8")
    assert all(f'kit.define("{name}"' in defined for name in applets), applets
    for label in re.findall(r"\{\{ref:fig:([\w-]+)\}\}", notes):
        assert f"::: figure {label}\n" in notes, label
    for label in re.findall(r"\{\{ref:eq:([\w-]+)\}\}", notes):
        assert f"{{#eq:{label}}}" in notes, label


def test_the_reference_derives_in_full_what_the_lesson_quotes():
    reference = text().split("## Reference", 1)[1]
    for derivation in (
        "#### The work–energy theorem for any force",
        "#### Work and kinetic energy in two frames",
        "#### Conservative forces, paths and the curl",
        "#### The uniform field as the limit of the planet's pull",
        "#### Noether's theorem for one body, and for many",
        "#### Perpetual motion, and why the potential energy of a weight is m g h",
        "#### Euler's energy drift",
    ):
        assert derivation in reference, derivation


def test_the_notes_cite_tier_3s_literature_by_course_instructor_and_lecture():
    notes = text()
    for citation in (
        "MIT 8.01", "Lewin", "Lecture 11", "Lecture 10", "Lecture 12", "Lecture 3", "Mattuck",
        "Lecture 2", "archive.org/details/MIT8.01F99", "Noether", "Invariante Variationsprobleme",
        "Feynman", "Chapter 4", "Galileo", "Hulse",
    ):  # fmt: skip
        assert citation in notes, citation


def test_the_notes_state_every_tier_3_assumption_by_its_id_with_its_registered_statement():
    notes = text()
    held = [entry for entry in readings.assumptions_held() if entry["tier"] == 3]
    assert {f"A3.{n}" for n in range(1, 12)} <= {entry["id"] for entry in held}
    for entry in held:
        assert f"| {entry['id']} |" in notes, entry["id"]
        assert entry["statement"] in notes, entry["id"]


def test_the_notes_name_every_tier_3_preset_and_link_it():
    notes = text()
    assert tier3()
    for preset in tier3():
        assert f"[{preset.name}](preset:{preset.key})" in notes, preset.key


def test_every_tier_3_preset_shows_a_scenario_in_the_coverage_table():
    notes = text()
    start = notes.find(COVERAGE)
    table = notes[start : notes.find("\n#", start + len(COVERAGE))]
    shown = set(re.findall(r"\]\(preset:([A-Z0-9_]+)\)", table))
    assert shown == {preset.key for preset in tier3()}
    rows = [line for line in table.splitlines() if line.startswith("| ")][1:]
    assert len(rows) >= len(tier3())


def test_the_notes_name_the_trigger_test_and_it_exists():
    notes = text()
    assert "tests/test_tier3_energy_drift.py" in notes
    assert (ROOT / "tests" / "test_tier3_energy_drift.py").exists()


def test_the_notes_say_what_is_left_out_and_which_tier_brings_it():
    left_out = text().split("### Deliberately left out", 1)[1].split("### Departures", 1)[0]
    for item in (
        "Momentum", "spring", "Friction", "Lagrangian", "Euler's drift", "Tier 4", "Tier 9",
        "Tier 5", "Tier 10", "Tiers 8, 9 and 12", "Tier 11c", "A5.16",
    ):  # fmt: skip
        assert item in left_out, item
