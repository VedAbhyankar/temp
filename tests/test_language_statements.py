"""The statements typed (sprint B18b, docs/project/plans/language_spec.md sections 3.3, 3.2 and 12.2): S20 to S29, the
readings of S6 read from simulation/language_next/tables/readings.toml, and E407, E408, E414 to E417 at their spans
with the words of the error table. The golden cases of these codes give their `.out` files; a golden whose example
lacks a line the checker needs is a strict xfail with its reason (the sweep adds those lines).
"""

from __future__ import annotations

import importlib
from pathlib import Path

import pytest

from simulation.language_next import errors, names, parser, statements, tables

ROOT = Path(__file__).resolve().parents[1]
ACCEPTED = ROOT / "tests" / "language" / "accepted"
GOLDEN = ROOT / "tests" / "language" / "golden"
HEADER = 'language 1\nscene "Example"\n'
TWO_AXES = HEADER + "axes 2\n"
FILE = "program.scene"


def check(text, file=FILE):
    """The statements' errors and undecided cases of a program, after the parser and the names."""
    parsed = parser.parse_program(text, path=file)
    assert parsed.tree is not None, parsed.errors
    resolution = names.resolve(parsed.tree, file=file, source=text, declared=parsed.declared)
    return statements.check(parsed.tree, file=file, source=text, resolution=resolution)


def only(found, code):
    matches = [e for e in found.errors if e.code == code]
    assert len(matches) == 1, [e.code + " " + e.message for e in found.errors]
    return matches[0]


def codes(found):
    return [e.code for e in found.errors]


# ---- S6: the readings table ----------------------------------------------------------------------------------------


def test_each_reading_row_names_a_reading_the_engine_gives():
    """The source of each row is a function of simulation/readings.py, or a method of Scene; the module imports."""
    readings = tables.load_readings()
    scene_module = importlib.import_module("simulation.scene")
    readings_module = importlib.import_module("simulation.readings")
    for row in readings.rows:
        path, _, symbol = row.source.partition(":")
        name = symbol.split(" ")[0]
        if path == "simulation/readings.py":
            assert hasattr(readings_module, name), row.source
        else:
            assert path == "simulation/scene.py", row.source
            owner, _, method = name.partition(".")
            assert owner == "Scene" and hasattr(scene_module.Scene, method), row.source


def test_the_typed_rows_carry_the_engine_dimensions():
    """Exponents of mass, length, time, current, temperature: a velocity is L T^-1, a charge is I T (A s)."""
    body = tables.load_readings().members("body")
    assert body["v"].dimension == (0, 1, -1, 0, 0)
    assert body["a"].dimension == (0, 1, -2, 0, 0)
    assert body["charge"].dimension == (0, 0, 1, 1, 0)
    assert tables.load_readings().members("event")["time"].dimension == (0, 0, 1, 0, 0)


def test_the_members_of_S6_are_the_table_members():
    readings = tables.load_readings()
    assert set(readings.members("body")) == {"x", "v", "a", "mass", "charge", "proper_time", "lifetime"}
    assert set(readings.members("event")) == {"[k]", "time"}
    assert readings.members("body")["proper_time"].tier == "13b"
    assert readings.members("body")["charge"].tier == "11a"


def test_a_row_missing_its_since_is_refused_with_the_name_of_the_field(tmp_path):
    (tmp_path / "readings.toml").write_text(
        '[[reading]]\nowner = "body"\nmember = "x"\nshape = "vector"\naxes = true\n'
        'dimension = { length = 1 }\nangle = 0\ntier = "0"\nsource = "s"\n',
        encoding="utf-8",
    )
    with pytest.raises(tables.TableError, match="since"):
        tables.load_readings(directory=tmp_path)


# ---- S20: a watch's condition --------------------------------------------------------------------------------------


def test_a_watch_reaching_a_target_of_the_readings_type_is_accepted():
    found = check(TWO_AXES + "body Ball\n  x (0, 20) m\nwatch landing: Ball.y reaches 0 m\n")
    assert codes(found) == []


def test_E401_at_a_watch_target_of_another_type_names_both_types():
    found = check(TWO_AXES + "body Ball\n  x (0, 20) m\nwatch landing: Ball.y reaches 1 s\n")
    error = only(found, "E401")
    assert (error.primary.line, error.primary.first, error.primary.last) == (6, 31, 33)
    assert error.message == "Ball.y is a length, and the target 1 s is a time."
    assert error.help == "watch for a place: Ball.y reaches 0 m."


# ---- S21: moments, and `at each` at the top of an ask --------------------------------------------------------------


def test_a_moment_that_is_a_length_is_E407_at_its_span():
    found = check(HEADER + "ask Ball.v at 3 m\n")
    error = only(found, "E407")
    assert (error.primary.line, error.primary.first, error.primary.last) == (3, 15, 17)
    assert error.message == "a moment is a time or an event, and 3 m is a length."
    assert error.help == "write a time, such as 3 s, or a watch's label."


def test_a_watch_label_and_a_time_are_moments():
    found = check(TWO_AXES + "body Ball\n  x (0, 20) m\n  a -9.8 m/s^2\nwatch landing: Ball.y reaches 0 m\n"
                  "ask Ball.y at landing\nask Ball.y at 1 s\n")
    assert codes(found) == []


def test_at_each_below_the_top_of_an_ask_is_E408_at_the_sample():
    found = check(TWO_AXES + "body Ball\n  x (0, 20) m\nwatch top: Ball.y max\n"
                  "compare Ball.y at each top with 3 m\n")
    error = only(found, "E408")
    assert (error.primary.line, error.primary.first, error.primary.last) == (7, 16, 26)
    assert error.message == "at each stands at the top of an ask"
    assert error.help == "ask READING at each EVENT"


def test_at_each_at_the_top_of_an_ask_is_accepted():
    found = check(TWO_AXES + "body Ball\n  x (0, 20) m\nwatch top: Ball.y max\nask Ball.y at each top\n")
    assert codes(found) == []


def test_an_expression_over_events_is_typed_as_a_time():
    found = check(TWO_AXES + "body Ball\n  x (0, 20) m\nwatch swing: Ball.y reaches 0 m\n"
                  "ask period = 2 * (swing[2].time - swing[1].time)\n")
    assert codes(found) == []


# ---- S24: variants -------------------------------------------------------------------------------------------------


def test_E414_for_a_word_that_is_no_switch_at_its_span():
    found = check(HEADER + "ask Muon.proper_time at arrival with step off\n")
    error = only(found, "E414")
    assert (error.primary.line, error.primary.first, error.primary.last) == (3, 38, 41)
    assert error.message == "step is no switch, so the variant cannot turn it off."


# ---- S25: evidence -------------------------------------------------------------------------------------------------


def test_E415_when_the_prediction_and_the_record_differ_in_dimension():
    found = check(TWO_AXES + "body Ball\n  x (0, 20) m\n"
                  'evidence "a theory": Ball.v.x at 0 s against dataset GRAVITATION "G"\n')
    error = only(found, "E415")
    assert error.message.startswith("the prediction is in m/s, and the record in ")
    assert error.help == "a prediction of the record's dimension"


# ---- S26: compare --------------------------------------------------------------------------------------------------


def test_E409_when_the_two_sides_of_a_compare_differ_in_type():
    found = check(HEADER + "body Ball\n  x 0 m\n  v 1 m/s\ncompare Ball.v with 3 m\n")
    error = only(found, "E409")
    assert error.message == "the two sides differ in type: m/s and m"


# ---- S27: find -----------------------------------------------------------------------------------------------------


def test_E416_at_a_tolerance_of_another_dimension_names_the_goal():
    text = (HEADER + "param elevation = 45 deg in [10 deg, 80 deg]\nbody Ball\n  x 0 m\n"
            "watch landing: Ball.x reaches 0 m\nask range = Ball.x at landing\n"
            "find elevation where range = 35 m within 1 s\n")
    error = only(check(text), "E416")
    assert (error.primary.line, error.primary.first, error.primary.last) == (8, 42, 44)
    assert error.message == "the tolerance 1 s is a time, and the goal range = 35 m is a length."
    assert error.help == "give the tolerance in the goal's dimension: within 1 cm."


def test_a_tolerance_of_the_goals_dimension_is_accepted():
    text = (HEADER + "param elevation = 45 deg in [10 deg, 80 deg]\nbody Ball\n  x 0 m\n"
            "watch landing: Ball.x reaches 0 m\nask range = Ball.x at landing\n"
            "find elevation where range = 35 m within 1 cm\n")
    assert codes(check(text)) == []


# ---- S28: model errors ---------------------------------------------------------------------------------------------


def test_E417_for_a_basis_that_is_none_of_the_three():
    found = check(HEADER + 'model error "truncation" 1 cm by "guess" from "book"\n')
    error = only(found, "E417")
    assert (error.primary.line, error.primary.first, error.primary.last) == (3, 34, 40)
    assert error.message == '"guess" is no basis of a model error.'


def test_a_model_error_with_a_known_basis_is_accepted():
    found = check(HEADER + 'model error "truncation" 1 cm by "sourced estimate" from "book"\n')
    assert codes(found) == []


# ---- S29: laws -----------------------------------------------------------------------------------------------------


def test_E413_for_a_law_the_laws_table_does_not_check():
    found = check(HEADER + "laws energy nonsense\n")
    error = only(found, "E413")
    assert (error.primary.line, error.primary.first, error.primary.last) == (3, 13, 20)
    assert error.message == "laws takes one of momentum, energy, angular_momentum; found nonsense."


def test_the_laws_the_table_checks_are_accepted():
    assert codes(check(HEADER + "laws momentum energy angular_momentum\n")) == []


# ---- what is undecided is reported; nothing is guessed --------------------------------------------------------------


def test_a_statement_over_an_undeclared_name_is_undecided_and_reports_nothing():
    found = check(HEADER + "ask x = Ghost + 1 m\n")
    assert codes(found) == []
    assert any("Ghost" in text for text in found.undecided)


# ---- the golden cases of these codes -------------------------------------------------------------------------------

STATEMENT_CODES = ("E307", "E308", "E407", "E408", "E414", "E415", "E416", "E417")
XFAIL = {
    "E308_no_such_axis": "the example lacks its `axes 2` line (B16 ruling: one axis unless `axes` says otherwise); "
                         "the sweep adds it",
    "E414_switch_off": "the switches relativity, gravitation, electrostatics and third_law are rows of the construct "
                       "table of Tiers 11a and 13b, still to be built, so the help names no switch",
    "E416_tolerance_unit": "the golden lacks the `param elevation` and `ask range` lines of the example of S27, so "
                           "the goal's type is not known to the checker",
}


def _golden_cases():
    for path in sorted(GOLDEN.glob("*.scene")):
        code = path.name.split("_")[0]
        if code in STATEMENT_CODES:
            marks = ()
            if path.stem in XFAIL:
                marks = (pytest.mark.xfail(strict=True, reason=XFAIL[path.stem]),)
            yield pytest.param(path, id=path.stem, marks=marks)


@pytest.mark.parametrize("path", list(_golden_cases()))
def test_golden_case_gives_its_out_file(path):
    text = path.read_text(encoding="utf-8")
    code = path.name.split("_")[0]
    parsed = parser.parse_program(text, path=path.name)
    resolution = names.resolve(parsed.tree, file=path.name, source=text, declared=parsed.declared)
    checked = statements.check(parsed.tree, file=path.name, source=text, resolution=resolution)
    own = [e for e in list(parsed.errors) + list(resolution.errors) + list(checked.errors) if e.code == code]
    rendered = errors.format_report(sorted(own, key=errors.sort_key), {path.name: text.split("\n")})
    assert rendered.strip() == path.with_suffix(".out").read_text(encoding="utf-8").strip()


# ---- the accepted examples raise no statement error ----------------------------------------------------------------


ACCEPTED_XFAIL = {
    "S24": "its `with relativity off` names a switch of the construct table's Tier 11a and 13b rows, still to be "
           "built; E414 stands until then",
}


@pytest.mark.parametrize("path", [
    pytest.param(p, id=p.stem, marks=(pytest.mark.xfail(strict=True, reason=ACCEPTED_XFAIL[p.stem]),)
                 if p.stem in ACCEPTED_XFAIL else ())
    for p in sorted(ACCEPTED.glob("*.scene"))
])
def test_an_accepted_example_has_no_statement_error(path):
    text = path.read_text(encoding="utf-8")
    checked = check(text, file=path.name)
    stray = [e for e in checked.errors if e.code in STATEMENT_CODES]
    assert stray == [], [e.code + " " + e.message for e in stray]
