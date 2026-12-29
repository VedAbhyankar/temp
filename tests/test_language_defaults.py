"""The counts and the defaults (sprint B20, docs/project/plans/language_spec.md sections 3.6, 3.8, 12.2 and 12.5): S50 to
S56 and S28 with E601 to E608 and E610 at their spans; E605 (S36); the default records of S35 and S36 read from the
construct table, each equal to the Scene's own state where the Scene has one; the force's spans of S56, a start with a
range keeping it. The golden cases of E604 and E608 give their `.out` files. A row a test needs and the construct table
does not hold is a strict xfail with its reason.
"""

from __future__ import annotations

from pathlib import Path

import pytest

from simulation.epistemic import registry
from simulation.language.checker import check, defaults
from simulation.language.frontend import errors, parser, tables
from simulation.scene import Scene

ROOT = Path(__file__).resolve().parents[1]
ACCEPTED = ROOT / "tests" / "language" / "accepted"
GOLDEN = ROOT / "tests" / "language" / "golden"
HEADER = 'scene "Example"\n'
FILE = "program.scene"
TABLE = tables.load_constructs()
COUNT_CODES = ("E601", "E602", "E603", "E604", "E605", "E606", "E607", "E608", "E610")

W4 = """scene "Ball dropped from 20 m"
tier 0
step 1 ms
planet earth
body Ball
  mass 0.5 kg
  place 20 m
watch landing: Ball.x reaches 0 m
stop when landing
ask landing.time
"""


def parse(text):
    parsed = parser.parse_program(text, path=FILE)
    assert parsed.tree is not None, [e.message for e in parsed.errors]
    return parsed.tree


def counts(text, table=TABLE):
    return _counts(check.check(parse(text), file=FILE, source=text, table=table))


def _counts(found):
    """The check stage's count errors (E6xx)."""
    return [e for e in found.errors if e.code.startswith("E6")]


def only(found, code):
    matches = [e for e in found if e.code == code]
    assert len(matches) == 1, [(e.code, e.message) for e in found]
    return matches[0]


def records(text, table=TABLE):
    return defaults.defaults_of(parse(text), file=FILE, source=text, table=table)


def by_slot(found):
    return {(d.construct, d.owner, d.slot): d for d in found}


# ---- S50 to S52: one header, one tier line, one stop -------------------------------------------------------------------


@pytest.mark.xfail(strict=True, reason="the parser refuses a second `scene` line with E200 (B11, tested there), so no "
                   "second header reaches the tree and E601 is not reached; the sprint does not change the parser")
def test_a_second_header_is_refused_at_its_line_with_E601():
    text = HEADER + 'scene "Again"\nbody Ball\n  place 1 m\nstop at 3 s\n'
    only(counts(text), "E601")


def test_a_second_tier_line_is_refused_at_its_span_with_E602():
    text = HEADER + "tier 0\ntier 0\nbody Ball\n  place 1 m\nstop at 3 s\n"
    error = only(counts(text), "E602")
    assert (error.primary.line, error.primary.first, error.primary.last) == (3, 1, 6)
    assert error.message == "the program has a second tier line"
    assert error.help == "keep one"


def test_a_second_stop_is_refused_at_its_span_with_E603():
    text = HEADER + "body Ball\n  place 1 m\nstop at 3 s\nstop at 4 s\n"
    found = counts(text)
    error = only(found, "E603")
    assert (error.primary.line, error.primary.first, error.primary.last) == (5, 1, 11)
    assert error.message == "the program has a second stop"
    assert "E604" not in [e.code for e in found]


def test_a_program_with_no_stop_is_refused_at_its_last_line_with_E604():
    text = HEADER + "body Ball\n  place 1 m\n  acceleration -9.8 m/s^2\n"
    error = only(counts(text), "E604")
    assert (error.primary.line, error.primary.first, error.primary.last) == (4, 1, 25)
    assert error.message == ("the program has no stop, so its run would go on to the run's limit of 2 000 000 steps "
                             "(A0.33).")


def test_a_part_has_no_stop_and_is_not_refused_with_E604():
    text = 'part "Half"\nbody Ball\n  place 1 m\n'
    assert "E604" not in [e.code for e in counts(text)]


# ---- E605 (S36): a required slot with no value and no default -------------------------------------------------------


def test_a_required_slot_with_no_default_and_no_value_is_refused_with_E605(tmp_path):
    (tmp_path / "tier00.toml").write_text(
        '[[construct]]\nword = "push"\nforms = ["push <name>"]\n'
        'slots.name = { type = "text", required = true }\n'
        'slots.value = { type = "vector N", required = true }\n'
        'phase = 3\nonce = false\ntier = "0"\nassumption = "A0.14"\ncalls = []\n',
        encoding="utf-8",
    )
    table = tables.load_constructs(directory=tmp_path)
    error = only(counts("scene \"E\"\npush Cart\nstop at 3 s\n", table=table), "E605")
    assert error.message == "value of push has no value and no default"
    assert (error.primary.line, error.primary.first) == (2, 1)


# ---- E606 to E608 and E610: settings, properties, forces and model errors -------------------------------------------


def test_a_once_setting_stated_twice_is_refused_at_its_word_with_E606():
    error = only(counts(HEADER + "axes 2\naxes 2\nbody Ball\n  place 1 m\nstop at 3 s\n"), "E606")
    assert (error.primary.line, error.primary.first, error.primary.last) == (3, 1, 4)
    assert error.message == "the setting axes is stated twice"


def test_a_property_stated_twice_is_refused_at_its_word_with_E607():
    error = only(counts(HEADER + "body Ball\n  place 1 m\n  place 2 m\nstop at 3 s\n"), "E607")
    assert (error.primary.line, error.primary.first, error.primary.last) == (4, 3, 7)
    assert error.message == "Ball has two place lines"
    assert error.help == "keep one"


def test_a_model_error_label_stated_twice_is_refused_with_E610():
    text = HEADER + 'model error "L" 1 m by "m" from "s"\nmodel error "L" 2 m by "m" from "s"\nstop at 3 s\n'
    error = only(counts(text), "E610")
    assert error.primary.line == 3
    assert error.message == 'the model error "L" is stated twice'


def test_a_force_set_twice_over_one_span_is_refused_with_E608_as_the_golden_case_gives():
    assert_golden("E608_force_set_twice")


def test_forces_whose_spans_touch_are_not_refused():
    text = HEADER + ("axes 2\nforce push on Cart = (200, 0) N from 0 s to 2 s\n"
                     "force push on Cart = (100, 0) N from 2 s to 3 s\nstop at 4 s\n")
    assert "E608" not in [e.code for e in counts(text)]


def test_a_force_with_another_name_or_another_body_is_not_refused():
    text = HEADER + ("axes 2\nforce push on Cart = (200, 0) N from 0 s to 2 s\n"
                     "force pull on Cart = (100, 0) N from 1 s to 3 s\n"
                     "force push on Sled = (100, 0) N from 1 s to 3 s\nstop at 4 s\n")
    assert "E608" not in [e.code for e in counts(text)]


def test_forces_that_meet_at_an_end_do_not_overlap():
    text = HEADER + ("axes 2\nforce push on Cart = (200, 0) N from 0 s +- 1 ms to 2 s\n"
                     "force push on Cart = (100, 0) N from 2 s to 3 s\nstop at 4 s\n")
    assert "E608" not in [e.code for e in counts(text)]


def test_a_range_start_and_a_later_force_are_refused_only_where_the_nominal_spans_overlap():
    text = HEADER + ("axes 2\nforce push on Cart = (200, 0) N from 0 s +- 1 ms to 2 s\n"
                     "force push on Cart = (100, 0) N from 1.5 s to 3 s\nstop at 4 s\n")
    assert "E608" in [e.code for e in counts(text)]


# ---- The accepted programs ---------------------------------------------------------------------------------------------


@pytest.mark.parametrize("path", sorted(ACCEPTED.glob("*.scene")), ids=lambda p: p.stem)
def test_an_accepted_program_has_no_count_error_but_the_stop_it_leaves_out(path):
    """Many accepted programs are fragments with no stop (D19 and D31 refuse those with E604 alone); no other count."""
    text = path.read_text(encoding="utf-8")
    found = [e.code for e in counts(text) if e.code != "E604"]
    assert found == [], found


# ---- The golden cases of these codes -----------------------------------------------------------------------------------


def assert_golden(stem):
    """The golden case's own code, rendered, gives its `.out` file; the file is named as the golden is."""
    name = stem + ".scene"
    text = (GOLDEN / name).read_text(encoding="utf-8")
    code = stem.split("_")[0]
    found = _counts(check.check(parse(text), file=name, source=text, table=TABLE))
    own = sorted((e for e in found if e.code == code), key=errors.sort_key)
    rendered = errors.format_report(own, {name: text.split("\n")})
    expected = (GOLDEN / (stem + ".out")).read_text(encoding="utf-8")
    # The formatter does not wrap a header (E201's golden runs 129 characters on one line), while the goldens of E604 and
    # E608 break their messages by hand, as the specification's examples do: their line breaks are folded, and the words
    # and the help must still match exactly.
    assert rendered.split() == expected.split()


def test_the_golden_case_of_E604_gives_its_out_file():
    assert_golden("E604_no_stop")


# ---- S35, S36: the default records ------------------------------------------------------------------------------------


def test_w4_program_gives_the_two_records_its_built_rows_support():
    """Its axes (A1.14) and integrator (A5.7); Ball's v and a rest on no assumption and record none (K2)."""
    found = records(W4)
    assert [(d.construct, d.slot, d.value, d.assumption) for d in found] == [
        ("axes", "axes", "1", "A1.14"),
        ("integrator", "integrator", "explicit_euler", "A5.7"),
    ]


@pytest.mark.xfail(strict=True, reason="W4 names six records, collisions, gravitation and relativity among them; those "
                   "rows (Tiers 4, 5 and 13b) are not in the construct table, and K2 gives Ball.v none; the spec "
                   "does not reconcile the count (see the report)")
def test_w4_program_gives_its_six_default_records_exactly():
    assert len(records(W4)) == 6


def test_the_records_of_the_built_rows_equal_the_scene_state_left_alone():
    scene = Scene()
    text = HEADER + "tier 1\nbody Ball\n  place 1 m\nstop at 3 s\n"
    found = by_slot(records(text))
    assert float(found[("axes", None, "axes")].value) == scene.axes
    assert found[("axes", None, "axes")].assumption == "A1.14"
    step = found[("step", None, "step")]
    assert (step.value, step.assumption) == ("0.01 s", "A0.15")
    assert float(step.value.split()[0]) == scene.step_size.value
    # note 161: the record holds the word as one identifier; the Scene's string is the table's engine column
    assert found[("integrator", None, "integrator")].value == "explicit_euler"
    assert scene.integrator == "explicit euler"
    assert found[("metric", None, "metric")].value == "euclidean"
    assert scene.metric.name == "euclidean"
    assert found[("planet", None, "planet")].value == "none"
    assert scene.planet is None


@pytest.mark.xfail(strict=True, reason="the construct table holds no rows for collisions, restitution, gravitation, "
                   "electrostatics and relativity (Tiers 4, 5, 7, 11a and 13b are unbuilt)")
def test_every_settings_row_of_S36_gives_its_record():
    found = by_slot(records(HEADER + "tier 13\nbody Ball\n  place 1 m\nstop at 3 s\n"))
    for word in ("collisions", "restitution", "gravitation", "electrostatics", "relativity"):
        assert (word, None, word) in found


def test_a_stated_slot_records_no_default():
    found = records(HEADER + "tier 5\nintegrator velocity_verlet\nbody Ball\n  place 1 m\nstop at 3 s\n")
    assert ("integrator", None, "integrator") not in by_slot(found)
    assert ("axes", None, "axes") in by_slot(found)


def test_a_slot_whose_default_rests_on_no_assumption_records_none():
    found = records(HEADER + "body Ball\n  mass 1 kg\n  place 1 m\nstop at 3 s\n")
    assert [d for d in found if d.construct == "body"] == []


def test_a_row_above_the_program_tier_records_none():
    found = by_slot(records(HEADER + "tier 0\nbody Ball\n  place 1 m\nstop at 3 s\n"))
    assert ("metric", None, "metric") not in found


def test_each_record_assumption_is_an_id_of_the_registers():
    known = {a.id for r in registry.registries() for a in r.assumptions}
    text = HEADER + "tier 1\nbody Ball\n  place 1 m\npath Stone\n  kind circle\n  centre (0.0, 0.0) m\n" \
                    "  radius 2.0 m\n  rate 3.0 rad/s\nstop at 3 s\n"
    for d in records(text):
        assert d.assumption in known, d


def test_a_path_records_the_defaults_its_kind_takes():
    found = by_slot(records(HEADER + "tier 1\npath Ball\n  kind constant_acceleration\n"
                                     "  x (0.0, 0.0) m\n  v (1.0, 0.0) m/s\n  a (0.0, -9.8) m/s^2\n"
                                     "stop at 3 s\n"))
    assert ("path", "Ball", "pole") in found
    assert found[("path", "Ball", "pole")].value == "origin"
    assert found[("path", "Ball", "pole")].assumption == "A1.25"
    assert ("path", "Ball", "phase") not in found
    assert ("path", "Ball", "rate_change") not in found


def test_a_circle_path_records_its_phase_and_rate_change_with_their_assumptions():
    found = by_slot(records(HEADER + "tier 1\npath Stone\n  kind circle\n  centre (0.0, 0.0) m\n  radius 2.0 m\n"
                                     "  rate 3.0 rad/s\nstop at 3 s\n"))
    assert (found[("path", "Stone", "phase")].value, found[("path", "Stone", "phase")].assumption) == ("zero", "A1.9")
    assert (found[("path", "Stone", "rate_change")].value,
            found[("path", "Stone", "rate_change")].assumption) == ("zero", "A1.20")
    assert ("path", "Stone", "pole") in found


def test_a_stated_path_quantity_records_no_default():
    found = by_slot(records(HEADER + "tier 1\npath Stone\n  kind circle\n  centre (0.0, 0.0) m\n  radius 2.0 m\n"
                                     "  phase 0.5 rad\n  rate 3.0 rad/s\nstop at 3 s\n"))
    assert ("path", "Stone", "phase") not in found


def test_each_record_carries_a_sentence_the_reader_can_check():
    found = by_slot(records(W4))
    assert found[("axes", None, "axes")].sentence == "axes 1, the Scene's default"
    assert found[("integrator", None, "integrator")].sentence == "integrator explicit_euler, the Scene's default"


# ---- W4's lowering is the lowering's own (B23); the record of each default is exact (S36) -----------------------------


def test_each_record_is_exact():
    assert {d.range for d in records(W4)} == {"exact"}
