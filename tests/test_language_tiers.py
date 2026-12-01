"""Sprint B19 of docs/project/plans/language_spec.md (section 12.2): the tiers, the bends and the axes, checked by
simulation/language/stance.py.

S30: the tier a program needs is the latest tier among its constructs, its words and its functions, read against
physics/tiers.py's LABELS; a stated tier that is no label is E501, and each construct above a stated tier is E502 at its
span. S31: a planet exempts the mass's tier. S33: a bend is checked against simulation.universe.BENDS (E503, which lists
the bendable ids) and its form (E504). S34: the program's vectors have one count of components (E419), a stated axes
equals it (E420), and a view suits it (E422). The golden cases of these codes are in tests/language/golden/, the accepted
programs in tests/language/accepted/.
"""

import shutil
from pathlib import Path

import pytest

from simulation.language import check, errors, names, parser, stance, statements, tables

ROOT = Path(__file__).resolve().parents[1]
ACCEPTED = ROOT / "tests" / "language" / "accepted"
GOLDEN = ROOT / "tests" / "language" / "golden"
CONSTRUCTS = ROOT / "simulation" / "language" / "tables" / "constructs"
HEADER = 'language 1\nscene "Example"\n'
FILE = "program.scene"
STANCE_CODES = {"E419", "E420", "E422", "E501", "E502", "E503", "E504"}
PHASES = {"E419": "types", "E420": "types", "E422": "types", "E501": "tiers", "E502": "tiers", "E503": "tiers",
          "E504": "tiers"}

# A row of Tier 7's collisions, which is not built yet (the K-rows of Tier 7 are later sprints): a copy of the table
# with this one synthetic row, for E502 at a word of a word slot.
COLLISIONS = '''
[[construct]]
word = "collisions"
forms = ["collisions <rule>"]
slots.rule = { type = "word: elastic | contact", required = true, words = { "elastic" = { tier = "4", assumption = "A4.8" }, "contact" = { tier = "7", assumption = "A7.1" } } }
phase = 2
once = true
tier = "4"
assumption = "A4.8"
since = 1
calls = []
'''

# The golden cases that wait for a row or a decision the specification leaves open (strict xfail, reason stated).
XFAIL = {
    "E502_tier_needed": "collisions contact needs its row of Tier 7, which is not built (a later K-row); the golden's "
                        "name 'contacts' is no title in the assumptions register (A7.1 is 'A shape has an outline')",
    "E503_unknown_bend": "the golden lists six ids from the specification's example; the ladder's first six are "
                         "A0.2, A0.8, A0.17, A0.44, A1.3 and A1.5; the golden's help is wrapped over two lines",
}


def run(text, file=FILE, table=None):
    """The stance's result, and every error the parse, the names, the slots and the statements give for the program."""
    program = parser.parse_program(text, path=file)
    assert program.tree is not None, program.errors
    resolution = names.resolve(program.tree, file=file, source=text, declared=program.declared)
    found = list(program.errors) + list(resolution.errors)
    found += list(statements.check(program.tree, file=file, source=text, resolution=resolution).errors)
    found += list(check.check(program.tree, file=file, sources={file: text.split("\n")}, names=resolution).errors)
    result = stance.check(program.tree, file=file, source=text, table=table)
    return result, found + list(result.errors)


def only(result, code):
    matching = [error for error in result.errors if error.code == code]
    assert len(matching) == 1, [error.code for error in result.errors]
    return matching[0]


def span_of(error):
    return (error.primary.line, error.primary.first, error.primary.last)


def _table_with(tmp_path):
    """The construct table of tables/ with the collisions row added in a copy's file."""
    folder = tmp_path / "constructs"
    shutil.copytree(CONSTRUCTS, folder)
    (folder / "tier07.toml").write_text(COLLISIONS, encoding="utf-8")
    return tables.load_constructs(directory=folder)


# ---- S30: the tier a program needs ----------------------------------------------------------------------------------

def test_the_tier_a_program_needs_is_the_latest_tier_of_its_constructs_and_words():
    result, _ = run(HEADER + "axes 2\nbody Ball\n  x (0, 0) m\nintegrator velocity_verlet\n")
    assert result.needed == "5"
    assert result.tier == "5"
    assert result.errors == ()


def test_a_program_with_no_tier_line_stands_on_the_tier_it_needs_through_its_functions():
    result, _ = run(HEADER + "body Ball\n  x (0, 0) m\n  v polar(20 m/s, 45 deg)\n")
    assert (result.needed, result.tier) == ("1", "1")
    assert result.errors == ()


def test_a_stated_tier_above_the_one_needed_is_accepted_and_both_are_recorded():
    result, _ = run(HEADER + "tier 9\nbody Ball\n  x (0, 0) m\nintegrator velocity_verlet\n")
    assert (result.needed, result.tier) == ("5", "9")
    assert result.errors == ()


def test_a_stated_tier_that_is_no_label_is_E501_at_the_label_with_the_nearest_labels():
    result, _ = run(HEADER + "tier 99\nbody Ball\n  x (0, 0) m\n")
    error = only(result, "E501")
    assert span_of(error) == (3, 6, 7)
    assert error.message == "99 is no tier of the ladder."
    assert error.help.startswith("the nearest labels: ")
    assert "9" in error.help


def test_a_construct_above_a_stated_tier_is_E502_at_its_phrase_with_the_tier_and_assumption():
    result, _ = run(HEADER + "tier 4\nbody Ball\n  x (0, 0) m\nintegrator velocity_verlet\n")
    error = only(result, "E502")
    assert span_of(error) == (6, 12, 26)
    assert error.message == "this scene stands on Tier 4, and integrator velocity_verlet needs Tier 5 (A5.7)."
    assert error.help == "write tier 5, or leave integrator velocity_verlet out."


def test_every_construct_above_the_stated_tier_is_reported_each_at_its_span(tmp_path):
    table = _table_with(tmp_path)
    text = HEADER + "tier 4\ncollisions contact\nbody Ball\n  x (0, 0) m\nintegrator velocity_verlet\n"
    result, _ = run(text, table=table)
    assert [error.code for error in result.errors] == ["E502", "E502"]
    assert span_of(result.errors[0]) == (4, 12, 18)
    assert result.errors[0].message == "this scene stands on Tier 4, and collisions contact needs Tier 7 (A7.1)."
    assert span_of(result.errors[1]) == (7, 12, 26)


def test_a_function_above_the_stated_tier_is_E502_at_the_call():
    result, _ = run(HEADER + "tier 0\nbody Ball\n  x (0, 0) m\n  v polar(20 m/s, 45 deg)\n")
    error = only(result, "E502")
    assert span_of(error) == (6, 5, 25)
    assert error.message == "this scene stands on Tier 0, and polar(20 m/s, 45 deg) needs Tier 1 (A1.14)."


def test_a_planet_exempts_the_mass_from_its_tier():
    text = HEADER + "tier 0\nplanet earth\nbody Ball\n  mass 0.5 kg\n  x (0, 0) m\n"
    assert run(text)[0].errors == ()
    result, _ = run(text.replace("planet earth\n", ""))
    assert [error.code for error in result.errors] == ["E502"]


def test_a_program_with_a_mass_and_no_tier_line_needs_the_mass_tier():
    result, _ = run(HEADER + "body Ball\n  mass 0.5 kg\n  x (0, 0) m\n")
    assert result.needed == "2"


# ---- S33: bends ------------------------------------------------------------------------------------------------------

def test_a_bend_naming_no_bendable_assumption_is_E503_with_the_bendable_ids():
    result, _ = run(HEADER + "bend A99.1 on\n")
    error = only(result, "E503")
    assert span_of(error) == (3, 6, 10)
    assert error.message == "A99.1 is no assumption a scene may bend."
    assert error.help.startswith("the bendable assumptions are A0.2, A0.8, A0.17, A0.44, A1.3, A1.5, ...; ")


def test_a_bend_is_read_at_the_tier_of_its_assumption():
    result, _ = run(HEADER + "tier 6\nbend A7.6 0 to 2\n")
    error = only(result, "E502")
    assert span_of(error) == (4, 6, 9)
    assert error.message == "this scene stands on Tier 6, and bend A7.6 needs Tier 7 (A7.6)."


def test_a_bend_written_in_its_form_is_accepted():
    result, _ = run(HEADER + "tier 7\nbend A7.6 0 to 2\n")
    assert result.errors == ()
    assert result.needed == "7"


def test_a_bend_whose_form_is_not_the_assumptions_is_E504_at_the_phrase():
    result, _ = run(HEADER + "tier 7\nbend A7.6 on\n")
    error = only(result, "E504")
    assert span_of(error) == (4, 11, 12)
    assert error.message == "the bend of A7.6 takes a range, L to U; found a switch, on."
    assert error.help == "write A7.6's value as a range, L to U."


@pytest.mark.parametrize(
    "line, needed",
    [("bend A0.8 on", "0"), ("bend A0.44 exact", "0"), ("bend A1.14 4", "1"), ("bend A11.3 0.5", "11a")],
)
def test_the_forms_of_the_registers_bends_are_accepted(line, needed):
    result, _ = run(HEADER + line + "\n")
    assert result.errors == ()
    assert result.needed == needed


def test_a_bend_with_a_unit_takes_a_quantity_and_a_plain_number_is_E504():
    result, _ = run(HEADER + "tier 1\nbend A1.5 0.5\n")
    error = only(result, "E504")
    assert error.message == "the bend of A1.5 takes a quantity in 1/s; found a number, 0.5."


# ---- S34: the program's axes -----------------------------------------------------------------------------------------

def test_vectors_of_one_count_stand_on_that_count_with_no_axes_line():
    result, _ = run(HEADER + "body Ball\n  x (0, 0) m\n  v polar(20 m/s, 45 deg)\n")
    assert result.axes == 2
    assert result.errors == ()


def test_a_program_with_no_vector_has_one_axis():
    result, _ = run(HEADER + "body Ball\n  mass 0.5 kg\n")
    assert result.axes == 1


def test_vectors_of_two_counts_are_E419_at_the_first_with_the_other_as_a_secondary_span():
    result, _ = run(HEADER + "axes 3\nbody Ball\n  x (0, 0, 0) m\n  v polar(20 m/s, 45 deg)\n")
    error = only(result, "E419")
    assert span_of(error) == (5, 5, 15)
    assert error.primary.label == "3 components"
    assert [(s.line, s.first, s.last, s.label) for s in error.secondary] == [(6, 5, 25, "2 components")]
    assert error.message == "the program's vectors have different counts of components."


def test_a_stated_axes_that_the_vectors_do_not_have_is_E420_at_the_count():
    result, _ = run(HEADER + "axes 3\nbody Ball\n  x (0, 0) m\n")
    error = only(result, "E420")
    assert span_of(error) == (3, 6, 6)
    assert error.message == "the program states 3 axes, and its vectors have 2 components."
    assert error.help == "write axes 2, the count its vectors have, or vectors of 3 components."


def test_a_stated_axes_that_the_vectors_have_is_accepted():
    result, _ = run(HEADER + "axes 2\nbody Ball\n  x (0, 0) m\n")
    assert result.errors == ()


def test_a_view_that_does_not_show_the_scene_is_E422_at_the_view_word():
    result, _ = run(HEADER + "  view solid\naxes 2\nbody Ball\n  x (0, 0) m\n")
    error = only(result, "E422")
    assert error.message == "the view solid does not show a scene of 2 axes."
    assert error.help == "the views for 2 axes: vertical, horizontal, plane or systems."


def test_a_view_that_suits_the_axes_is_accepted():
    result, _ = run(HEADER + "  view plane\naxes 2\nbody Ball\n  x (0, 0) m\n")
    assert result.errors == ()
    result, _ = run(HEADER + "  view systems\nbody Ball\n  x (0) m\n")
    assert result.errors == ()


def test_each_code_of_this_sprint_has_the_phase_the_table_gives():
    for code, phase in PHASES.items():
        assert errors.CODES[code]["phase"] == phase


# ---- the accepted programs and the golden cases ---------------------------------------------------------------------

@pytest.mark.parametrize("path", sorted(ACCEPTED.glob("*.scene")), ids=lambda path: path.stem)
def test_each_accepted_program_passes_the_stance(path):
    result, _ = run(path.read_text(encoding="utf-8"), file=path.name)
    assert [error for error in result.errors if error.code in STANCE_CODES] == []


GOLDEN_STANCE = ROOT / "tests" / "language" / "golden_stance"  # the cases this sprint writes (the spec gives none)


def _golden_cases():
    for path in sorted(GOLDEN.glob("*.scene")) + sorted(GOLDEN_STANCE.glob("*.scene")):
        if path.name.split("_")[0] in STANCE_CODES:
            marks = ()
            if path.stem in XFAIL:
                marks = (pytest.mark.xfail(strict=True, reason=XFAIL[path.stem]),)
            yield pytest.param(path, id=path.stem, marks=marks)


@pytest.mark.parametrize("path", list(_golden_cases()))
def test_golden_case_gives_its_out_file(path):
    text = path.read_text(encoding="utf-8")
    code = path.name.split("_")[0]
    _, found = run(text, file=path.name)
    own = [error for error in found if error.code == code]
    rendered = errors.format_report(sorted(own, key=errors.sort_key), {path.name: text.split("\n")})
    assert rendered.strip() == path.with_suffix(".out").read_text(encoding="utf-8").strip()


def test_the_word_none_of_planet_carries_no_tier_and_is_no_planet():
    # `planet none` names no planet (S31): the word itself needs no tier, so a Tier 0 program with it stays at Tier 0,
    # and its mass alone is what is refused above Tier 0 (the exemption of S31 is for a planet other than none).
    result, _ = run(HEADER + "tier 0\nplanet none\n")
    assert result.errors == ()
    assert result.needed == "0"
    result, _ = run(HEADER + "tier 0\nplanet none\nbody Ball\n  mass 0.5 kg\n  x (0, 0) m\n")
    error = only(result, "E502")
    assert "mass" in error.message and "none" not in error.message
