"""Tier 4's notes, docs/notes/tier_notes/tier4.md, as a lesson in Tier 2's form: momentum
earned from the third law and from the sameness of space, impulse and the centre of
mass, and collisions, what momentum fixes and what it leaves to energy, each with why it
must be so, what breaks without it and where it holds, Newton's pendulums set against
Descartes's rules in standard uncertainties; then the reference: the derivations behind
the tier, its literature by course, instructor and lecture, every assumption it makes by
id, every preset by name and in the table of every scenario, what it deliberately leaves
out, where it departs from the spec and why, and the trigger to leave. Each figure and
applet the lesson places is defined in the files for Tier 4."""

import re

from registry_checks import ROOT

from simulation import presets
from simulation.observables import readings
from viz.chrome.latex_text import convert

NOTES = ROOT / "docs" / "notes" / "tier_notes" / "tier4.md"
FIGURES = ROOT / "tools" / "book_figures" / "tier4.py"
APPLETS = ROOT / "docs" / "book" / "applets" / "tier4.js"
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


def tier4():
    return [preset for preset in presets.ALL if preset.tier == 4]


def test_the_notes_open_on_the_tier_and_have_their_sections_in_order():
    notes = text()
    assert notes.splitlines()[0] == "# Tier 4: momentum, impulse, and two point masses colliding"
    places = [notes.find(section) for section in SECTIONS]
    assert all(place >= 0 for place in places) and places == sorted(places)
    simulation, assumptions = notes.find("### The simulation"), notes.find("### Assumptions")
    assert simulation < notes.find(COVERAGE) < assumptions


def test_each_law_is_earned_with_its_reason_its_failure_and_its_domain():
    told = lesson()
    for law in ("## 1. Momentum", "## 2. Impulse", "## 3. Collisions"):
        section = told.split(law, 1)[1].split("\n## ", 1)[0]
        assert all(part in section for part in STORY), law


def test_momentum_is_derived_from_the_symmetry_of_space_and_broken_in_the_sandbox():
    told = lesson()
    for claim in (
        "Noether", "sameness", "THE_EARTH_RECOILS", "2.3481 × 10⁻²⁴", "set_planet(\"earth\")",
        "the planet's pull pulls from outside the bodies", "set_third_law(False)",
        "PAIR_PUSHES_ITSELF", "1.03531 m",
    ):  # fmt: skip
        assert claim in told, claim


def test_the_lesson_sets_newton_beside_descartes_in_standard_uncertainties():
    told = lesson()
    for claim in ("Descartes", "Principia Philosophiae", "0.018", "83.1σ", "55.4σ", "5 to 9",
                  "Huygens", "Wren", "Wallis"):  # fmt: skip
        assert claim in told, claim


def test_the_lesson_names_each_idealisation_with_its_limit_and_finite_propagation():
    told = lesson()
    for limit in ("inertial frame", "A2.20", "A5", "Nichols", "Tier 11c", "Tier 13b", "γ m v",
                  "Tier 6", "Tier 7", "Tier 9", "speed of sound"):  # fmt: skip
        assert limit in told, limit


def test_every_figure_and_applet_the_lesson_places_is_defined_for_tier_4():
    notes = text()
    figures = re.findall(r"\{\{svg:tier4\.(\w+)\}\}", notes)
    applets = re.findall(r"\{\{applet:(tier4\.\w+)\}\}", notes)
    assert len(figures) >= 3 and len(applets) >= 2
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
        "#### Momentum from the third law, for any number of bodies",
        "#### Momentum from the sameness of space",
        "#### The centre of mass",
        "#### The elastic collision, solved",
        "#### Two balls stacked",
        "#### Descartes's rules, computed",
        "#### The ball and the Earth",
    ):
        assert derivation in reference, derivation


def test_the_notes_cite_tier_4s_literature_by_course_instructor_and_lecture():
    notes = text()
    for citation in (
        "MIT 8.01", "Lewin", "Lecture 15", "Lecture 16", "Lecture 17",
        "archive.org/details/MIT8.01F99", "Feynman", "Chapter 10", "Invariante Variationsprobleme",
        "De motu corporum ex percussione", "Phil. Trans.", "Scholium", "Raspe", "Harter",
    ):  # fmt: skip
        assert citation in notes, citation


def test_the_notes_state_every_tier_4_assumption_by_its_id_with_its_registered_statement():
    notes = text()
    held = [entry for entry in readings.assumptions_held() if entry["tier"] == 4]
    assert {f"A4.{n}" for n in range(1, 13)} <= {entry["id"] for entry in held}
    for entry in held:
        assert f"| {entry['id']} |" in notes, entry["id"]
        assert entry["statement"] in notes, entry["id"]


def test_the_notes_name_every_tier_4_preset_and_link_it():
    notes = text()
    assert len(tier4()) >= 24
    for preset in tier4():
        assert f"[{preset.name}](preset:{preset.key})" in notes, preset.key


def test_every_tier_4_preset_shows_a_scenario_in_the_coverage_table():
    notes = text()
    start = notes.find(COVERAGE)
    table = notes[start : notes.find("\n#", start + len(COVERAGE))]
    shown = set(re.findall(r"\]\(preset:([A-Z0-9_]+)\)", table))
    # Every Tier 4 preset has its row. The table also keeps the Tier 4 scenarios whose presets moved to the tier of
    # what they need (THE_EARTH_RECOILS to Tier 5, gravitation; NEWTONS_PENDULUM_COLLISIONS to Tier 7, shapes): each
    # such row names a preset that exists.
    assert {preset.key for preset in tier4()} <= shown
    assert shown <= {preset.key for preset in presets.ALL}


def test_the_notes_name_the_trigger_test_and_it_exists():
    notes = text()
    assert "tests/test_tier4_spinning_disc.py" in notes
    assert (ROOT / "tests" / "test_tier4_spinning_disc.py").exists()
