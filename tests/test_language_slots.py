"""Sprint B18a of docs/project/plans/language_spec.md (section 12.2): the slots' types, checked by simulation/language_next/check.py.

S18: a slot's value has its slot's type, refused at the value's span with both types written as units (E401). S14: a
count is a whole number with no unit (E412). S15: a switch takes on or off (E418), a word slot one of its words (E413).
S17: a call's arguments are counted and named against the function table: a wrong count is E425 at the call, an
argument the function does not list is E426 at the argument. B18c: a let or a param whose value is a count fills a count
slot, read through the names' table (names.resolve); a let holding a length in a count slot is E412. The vector slot
takes V(n, D, k) of the scene's axes, Q(D, k) on a line, and Q(D, k) also in a plane or in space (the place along x).
K2's ruling: a block's properties are checked against its owner's slots. The tests use the construct table of the
tables/ folder, and a copy of it with three synthetic rows (a switch, a word slot and a quantity) for the codes no row
of Tiers 0 and 1 gives.
"""

import shutil
from pathlib import Path

import pytest

from simulation.language_next import check, errors, evaluate, names, parser, tables
from simulation.language_next import syntax as S

ROOT = Path(__file__).resolve().parents[1]
ACCEPTED = ROOT / "tests" / "language" / "accepted"
GOLDEN = ROOT / "tests" / "language" / "golden"
CONSTRUCTS = ROOT / "simulation" / "language_next" / "tables" / "constructs"
SLOT_CODES = {"E401", "E412", "E413", "E418"}

SYNTHETIC = '''
[[construct]]
word = "relay"
forms = ["relay <state>"]
slots.state = { type = "switch", required = true }
phase = 2
once = true
tier = "2"
assumption = "A2.1"
since = 1
calls = []

[[construct]]
word = "bounce"
forms = ["bounce <rule>"]
slots.rule = { type = "word: elastic | stick | contact | none", required = true }
phase = 2
once = true
tier = "2"
assumption = "A2.1"
since = 1
calls = []

[[construct]]
word = "restitution"
forms = ["restitution <restitution>"]
slots.restitution = { type = "quantity 1", required = true }
phase = 2
once = true
tier = "2"
assumption = "A2.1"
since = 1
calls = []
'''


@pytest.fixture(scope="module")
def synthetic_table(tmp_path_factory):
    folder = tmp_path_factory.mktemp("constructs")
    shutil.copytree(CONSTRUCTS, folder / "constructs")
    (folder / "constructs" / "tier20.toml").write_text(SYNTHETIC, encoding="utf-8")
    return tables.load_constructs(1, directory=folder / "constructs")


def run(text, table=None, file="program.scene"):
    parsed = parser.parse_program(text, path=file)
    assert parsed.tree is not None and not parsed.errors, [e.message for e in parsed.errors]
    return check.check(parsed.tree, file=file, sources={file: text.split("\n")}, table=table)


def run_with_names(text, file="program.scene"):
    """The check of a program with its lets and params valued (evaluate.expression) and its names resolved (B16)."""
    parsed = parser.parse_program(text, path=file)
    assert parsed.tree is not None and not parsed.errors, [e.message for e in parsed.errors]
    sources = {file: text.split("\n")}
    env = {}
    for statement in parsed.tree.body.statements:
        node = statement.alternative
        if isinstance(node, (S.Let, S.Param)):
            env[node.name.text] = evaluate.expression(node.value, file=file, sources=sources)
    resolution = names.resolve(parsed.tree, file=file, source=text)
    return check.check(parsed.tree, file=file, sources=sources, env=env, names=resolution)


def codes(result):
    return [error.code for error in result.errors]


def span(line, first, last, file="program.scene"):
    return errors.Span(file, line, first, last)


# ---- S18: a value has its slot's type (E401) ------------------------------------------------------------------------

def test_E401_a_mass_in_seconds_is_refused_at_its_value_with_both_types():
    result = run('language 1\nscene "Example"\nbody B\n  mass 2 s\n')
    assert codes(result) == ["E401"]
    assert result.errors[0].primary == span(4, 8, 10)
    assert result.errors[0].message == "a mass is in kg, and 2 s is a time."
    assert result.errors[0].help == "write the mass in kilograms, such as 2 kg."


def test_E401_an_x_on_a_line_is_a_length_and_a_mass_is_refused():
    result = run('language 1\nscene "Example"\nbody B\n  x 3 kg\n')
    assert codes(result) == ["E401"]
    assert result.errors[0].primary == span(4, 5, 8)
    assert result.errors[0].message == "an x is in m, and 3 kg is a mass."


def test_E401_a_mass_in_kilograms_is_accepted():
    assert codes(run('language 1\nscene "Example"\nbody B\n  mass 2 kg\n')) == []


def test_E401_a_dimensionless_slot_refuses_a_length(synthetic_table):
    result = run('language 1\nscene "Example"\nrestitution 2 m\n', table=synthetic_table)
    assert codes(result) == ["E401"]
    assert result.errors[0].primary == span(3, 13, 15)
    assert result.errors[0].message == "a restitution is a number with no unit, and 2 m is a length."
    assert result.errors[0].help == "write the restitution as a number, such as 2."


def test_E401_a_dimensionless_slot_takes_a_number(synthetic_table):
    assert codes(run('language 1\nscene "Example"\nrestitution 0.9\n', table=synthetic_table)) == []


# ---- S14: a count is a whole number with no unit (E412) -------------------------------------------------------------

POLYGON = 'language 1\nscene "Example"\naxes 2\npath Four\n  kind polygon\n  centre (0.0, 0.0) m\n  radius 10.0 m\n' \
          '  period 8.0 s\n  kicks {kicks}\n'


def test_E412_a_decimal_count_is_refused_at_its_value():
    result = run(POLYGON.format(kicks="3.7"))
    assert codes(result) == ["E412"]
    assert result.errors[0].primary == span(9, 9, 11)
    assert result.errors[0].message == "kicks is a count, and 3.7 is a decimal."
    assert result.errors[0].help == "write a whole number of kicks, such as 4."


@pytest.mark.parametrize("value, what", [("4 m", "a quantity"), ("2 + 2", "an expression")])
def test_E412_a_count_is_no_quantity_and_no_expression(value, what):
    result = run(POLYGON.format(kicks=value))
    assert codes(result) == ["E412"]
    assert result.errors[0].message == f"kicks is a count, and {value} is {what}."


def test_E412_a_whole_count_is_accepted():
    assert codes(run(POLYGON.format(kicks="4"))) == []


def test_E412_a_decimal_clock_places_is_refused():
    text = 'language 1\nscene "Example"\nclock register 0.1 s places 2.5\n'
    result = run(text)
    assert codes(result) == ["E412"]
    line = text.split("\n")[2]
    assert result.errors[0].primary == span(3, line.index("2.5") + 1, line.index("2.5") + 3)
    assert result.errors[0].message == "places is a count, and 2.5 is a decimal."


# ---- S15: switches and words (E418, E413) --------------------------------------------------------------------------

def test_E418_a_switch_takes_on_or_off(synthetic_table):
    result = run('language 1\nscene "Example"\nrelay maybe\n', table=synthetic_table)
    assert codes(result) == ["E418"]
    assert result.errors[0].primary == span(3, 7, 11)
    assert result.errors[0].message == "state is on or off."
    assert result.errors[0].help == "on, or off"


def test_E418_on_and_off_are_accepted(synthetic_table):
    assert codes(run('language 1\nscene "Example"\nrelay on\nrelay off\n', table=synthetic_table)) == []


def test_E413_a_word_slot_lists_its_words(synthetic_table):
    result = run('language 1\nscene "Example"\nbounce bouncy\n', table=synthetic_table)
    assert codes(result) == ["E413"]
    assert result.errors[0].primary == span(3, 8, 13)
    assert result.errors[0].message == "bounce takes one of elastic, stick, contact and none; found bouncy."
    assert result.errors[0].help.startswith("write bounce elastic")


def test_E413_a_listed_word_is_accepted(synthetic_table):
    assert codes(run('language 1\nscene "Example"\nbounce elastic\n', table=synthetic_table)) == []


def test_the_word_slot_of_integrator_takes_its_two_word_alternative():
    assert codes(run('language 1\nscene "Example"\nintegrator velocity_verlet\n')) == []


def test_E225_the_two_word_spelling_of_a_word_is_refused_with_its_one_identifier():
    """Note 161: `integrator velocity verlet` is the old spelling; the fix is the one identifier."""
    result = run('language 1\nscene "Example"\nintegrator velocity verlet\n')
    assert codes(result) == ["E225"]
    assert result.errors[0].help == "write integrator velocity_verlet"
    assert result.errors[0].primary == span(3, 12, 26)


def test_E225_the_two_word_spelling_of_explicit_euler_is_refused_too():
    result = run('language 1\nscene "Example"\nintegrator explicit euler\n')
    assert codes(result) == ["E225"]


# ---- S17: calls are counted (E425) and named (E426) against the function table -------------------------------------

def test_E425_a_call_with_one_argument_too_many_is_refused_at_the_call():
    result = run('language 1\nscene "Example"\nlet root = sqrt(4 m^2, 2 m)\n')
    assert codes(result) == ["E425"]
    assert result.errors[0].primary == span(3, 12, 27)
    assert result.errors[0].message == "sqrt takes 1 argument, and this call gives 2."
    assert result.errors[0].help == "the arguments sqrt's signature lists: a."
    assert result.undecided == ()


def test_E426_an_argument_the_function_does_not_list_is_refused_at_the_argument():
    result = run('language 1\nscene "Example"\nlet root = sqrt(b = 4 m^2)\n')
    assert codes(result) == ["E426"]
    assert result.errors[0].primary == span(3, 17, 25)
    assert result.errors[0].message == "sqrt has no argument named b."
    assert result.errors[0].help == "one of the names sqrt's signature lists: a."
    assert result.undecided == ()


def test_E425_and_E426_are_both_reported_for_one_call():
    result = run('language 1\nscene "Example"\nlet root = sqrt(b = 4 m^2, 2 m)\n')
    assert sorted(codes(result)) == ["E425", "E426"]
    assert result.undecided == ()


def test_a_call_in_a_slot_with_a_wrong_count_is_reported_once():
    result = run('language 1\nscene "Example"\nbody B\n  x sqrt(4 m^2, 2 m)\n')
    assert codes(result) == ["E425"]
    assert result.errors[0].primary == span(4, 5, 20)
    assert result.undecided == ()


def test_a_call_with_its_argument_named_as_the_table_names_it_is_decided():
    result = run('language 1\nscene "Example"\nlet root = sqrt(a = 4 m^2)\n')
    assert codes(result) == []
    assert result.undecided == ()


# ---- S14 (B18c): a let or a param whose value is a count fills a count slot, read through the names' table ----------

COUNT_PROGRAM = ('language 1\nscene "Example"\naxes 2\n{head}\npath Four\n  kind polygon\n  centre (0.0, 0.0) m\n'
                 '  radius 10.0 m\n  period 8.0 s\n  kicks k\n')


def test_a_let_holding_a_count_fills_a_count_slot():
    result = run_with_names(COUNT_PROGRAM.format(head="let k = 4"))
    assert codes(result) == []
    assert result.undecided == ()


def test_a_param_holding_a_count_fills_a_count_slot():
    result = run_with_names(COUNT_PROGRAM.format(head="param k = 4 in [3, 5]"))
    assert codes(result) == []
    assert result.undecided == ()


def test_a_let_holding_a_length_in_a_count_slot_is_E412():
    result = run_with_names(COUNT_PROGRAM.format(head="let k = 4 m"))
    assert codes(result) == ["E412"]
    assert result.errors[0].primary == span(10, 9, 9)
    assert result.errors[0].message == "kicks is a count, and k is a length."
    assert result.errors[0].help == "write a whole number of kicks, such as 4."


def test_a_let_holding_a_decimal_in_a_count_slot_is_E412():
    result = run_with_names(COUNT_PROGRAM.format(head="let k = 3.7"))
    assert codes(result) == ["E412"]
    assert result.errors[0].message == "kicks is a count, and k is a decimal."


# ---- the unit's words in a help (B18c): its name_text, in the plural, and per (the units table) ----------------------

def test_a_unit_is_named_in_words_by_its_name_text_in_the_plural_and_with_per():
    units = tables.load(1).units
    assert check.unit_words("kg", units) == "kilograms"
    assert check.unit_words("m", units) == "metres"
    assert check.unit_words("angle", units) == "radians"
    assert check.unit_words("kg/m^3", units) == "kilograms per cubic metre"
    assert check.unit_words("m/s^2", units) == "metres per square second"


# ---- K2's ruling and the vector slot (S18): a line, a plane, space -------------------------------------------------

def test_a_vector_of_two_components_makes_the_scene_a_plane_and_its_slot_takes_it():
    # S34 (B23's wiring): N is the count of the vectors a program writes, so (0, 0) m makes the scene two-dimensional.
    assert codes(run('language 1\nscene "Example"\nbody B\n  x (0, 0) m\n')) == []


def test_a_vector_in_a_quantity_slot_is_refused_as_a_vector_of_two_components():
    result = run('language 1\nscene "Example"\nbody B\n  mass (1 kg, 2 kg)\n')
    assert codes(result) == ["E401"]
    assert result.errors[0].primary == span(4, 8, 19)


def test_a_vector_slot_on_a_line_takes_the_place_along_x():
    assert codes(run('language 1\nscene "Example"\nbody B\n  x 3 m\n')) == []


def test_a_vector_slot_in_a_plane_takes_a_vector_of_two_components():
    assert codes(run('language 1\nscene "Example"\naxes 2\nbody B\n  x (0, 0) m\n')) == []


def test_a_vector_slot_in_a_plane_also_takes_the_place_along_x():
    assert codes(run('language 1\nscene "Example"\naxes 2\nbody B\n  x 3 m\n')) == []


def test_a_vector_of_three_components_in_a_plane_is_refused():
    result = run('language 1\nscene "Example"\naxes 2\nbody B\n  x (0, 0, 0) m\n')
    assert codes(result) == ["E401"]
    assert result.errors[0].message == ("an x is a vector of 2 components in m, or a place in m, and (0, 0, 0) m is a "
                                        "vector of 3 components in m.")


def test_a_block_property_that_is_no_slot_nor_property_is_E222():
    result = run('language 1\nscene "Example"\nbody B\n  colour red\n')
    assert codes(result) == ["E222"]


def test_a_name_in_a_slot_is_undecided_and_refuses_nothing():
    result = run('language 1\nscene "Example"\nbody B\n  x r\n')
    assert codes(result) == []
    assert result.undecided


# ---- the accepted programs and the golden cases --------------------------------------------------------------------

AXES_GAP = ("the example puts a vector of two components on a line with no `axes 2` line; a scene has one axis unless "
            "it states so (S36, A1.14), and the sweep adds the line (12.5, B16)")
ACCEPTED_GAPS = {}  # the examples state their axes since the sweep (12.5, B16)


def accepted_params():
    return [pytest.param(p, marks=pytest.mark.xfail(strict=True, reason=ACCEPTED_GAPS[p.name]))
            if p.name in ACCEPTED_GAPS else p for p in sorted(ACCEPTED.glob("*.scene"))]


@pytest.mark.parametrize("path", accepted_params(), ids=lambda p: p.name)
def test_an_accepted_program_has_no_slot_error(path):
    text = path.read_text(encoding="utf-8")
    parsed = parser.parse_program(text, path=path.name)
    assert parsed.tree is not None, path.name
    result = check.check(parsed.tree, file=path.name, sources={path.name: text.split("\n")})
    assert set(codes(result)) & SLOT_CODES == set(), [e.message for e in result.errors]


GAPS = {
    "E401a_omega_rad_s": "the body has no omega row: the construct table has no row of omega yet (a later tier)",
    "E401b_restitution_unit": "the scene's restitution is in a row of a later tier; the synthetic row of this test "
                              "module gives the same check",
    "E401c_target_time": "a watch is a statement of the watch sprints; the table holds constructs only",
    "E405_angle_argument": "a let's value is a value of no slot; B15b's evaluate types it, and the slot checker does not",
    "E412_count_decimal": "the golden is a fragment (`  kicks 3.7` with no path above it), so it does not parse; "
                          "its program is the POLYGON of this module",
    "E413_switch_word": "collisions has no row in the construct table yet (a later tier)",
}


def golden_cases():
    cases = []
    for out in sorted(p for code in ("E401", "E405", "E412", "E413", "E418", "E427") for p in GOLDEN.glob(code + "*.out")):
        marks = ()
        if out.stem in GAPS:
            marks = (pytest.mark.xfail(strict=True, reason=GAPS[out.stem]),)
        cases.append(pytest.param(out, marks=marks, id=out.stem))
    return cases


@pytest.mark.parametrize("out", golden_cases())
def test_a_golden_case_of_these_codes_gives_its_out_file(out):
    scene = out.with_suffix(".scene")
    text = scene.read_text(encoding="utf-8")
    parsed = parser.parse_program(text, path=scene.name)
    assert parsed.tree is not None
    found = list(parsed.errors) + list(check.check(parsed.tree, file=scene.name,
                                                   sources={scene.name: text.split("\n")}).errors)
    report = errors.format_report(sorted(found, key=errors.sort_key), {scene.name: text.split("\n")}) + "\n"
    assert report == out.read_text(encoding="utf-8")
