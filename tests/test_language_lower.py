"""Sprint B23 of docs/project/plans/language_spec.md (section 12.2): the lowering of W2 and W3 with the phases and the
stable order of I3, the conditions of K1, K2 and K3, and the corpus of Tiers 0 and 1 (tests/language/corpus).

W4's program lowers to its five calls and the default records the built rows give (B20's ruling). A force written above
its body is made after the body (D9). A row with `built = false` gives E224 (W11). The axes, the unless_any and the
builder of K1 to K3 are tested on the table as it stands and on rows written for the test.
"""

from __future__ import annotations

import math
import shutil
from pathlib import Path

import pytest

from simulation.language_next import form as F
from simulation.language_next import lower, tables
from simulation.language_next import expand

ROOT = Path(__file__).resolve().parents[1]
CORPUS = ROOT / "tests" / "language" / "corpus"
FIXTURES = ROOT / "tests" / "language" / "fixtures"
FILE = "program.scene"
HEADER = 'language 1\nscene "Example"\nstop at 1 s\n'  # E604: a program has a stop

W4 = """language 1
scene "Ball dropped from 20 m"
tier 0
step 1 ms
planet earth
body Ball
  mass 0.5 kg
  x 20 m
watch landing: Ball.x reaches 0 m
stop when landing
ask landing.time
"""

# A force of phase 4 and a row that is not built, written for the tests in a file of their own.
PUSH_ROW = """
[[construct]]
word = "push"
forms = ["push <body> by <value>"]
slots.body = { type = "ref body", required = true }
slots.value = { type = "quantity m/s", required = true }
phase = 4
once = false
tier = "0"
assumption = "A0.14"
since = 1
calls = [
  { method = "set_force", args = { object_id = "body", force = "value" }, when = "value" },
]
"""

SHOVE_ROW = PUSH_ROW.replace('word = "push"', 'word = "shove"').replace(
    'forms = ["push <body> by <value>"]', 'forms = ["shove <body> by <value>"]').replace(
    "since = 1", "built = false\nsince = 1")


def table_with(tmp_path, extra_text):
    """The construct table as it stands, with one more file of rows written for the test."""
    folder = tmp_path / "constructs"
    shutil.copytree(tables.CONSTRUCTS, folder)
    (folder / "tier00x.toml").write_text(extra_text, encoding="utf-8")
    return tables.load_constructs(directory=folder)


def calls_of(text, table=None):
    return lower.lower(text, file=FILE, table=table).calls


def methods(text, table=None):
    """The methods of the calls, without the stop that the header of every test program holds (E604)."""
    return [c.method for c in calls_of(text, table) if c.method != "stop_at_time"]


def value(call, name):
    return call.args[name].value


# ---- W4: five calls and the default records of the built rows -------------------------------------------------------


def test_w4_lowers_to_its_five_calls_in_phase_order():
    assert [(c.method, c.phase) for c in calls_of(W4)] == [
        ("set_step_size", 2),
        ("set_planet", 2),
        ("add_body", 3),
        ("watch_position", 5),
        ("stop_when", 6),
    ]


def test_w4_arguments_carry_their_values_causes_and_spans():
    dt, planet, body, watch, stop = calls_of(W4)
    dt_value = dt.args["dt"].value  # the ends are rounded outward (A0.8), so the value lies inside them
    assert dt_value.value == 0.001 and dt_value.lower <= 0.001 <= dt_value.upper
    assert dt_value.dimension == (0, 1, 0, 0, 0)
    assert dt.args["dt"].cause == "1 ms"
    assert dt.args["dt"].span == f"{FILE}:4:6-9"
    assert value(planet, "planet") == F.Word("earth")
    assert value(body, "name") == F.Text("Ball")
    assert body.args["x"].cause == "20 m"
    assert body.args["mass"].cause == "0.5 kg"
    assert set(body.args) == {"name", "x", "v", "mass"}  # radius has no default and is not stated: omitted
    assert body.args["v"].cause is None and body.args["v"].default is None  # zero, with no record (A0.14 is none)
    assert value(watch, "object_id") == F.Reference("body", "Ball")
    assert watch.args["x"].cause == "0 m"
    assert value(watch, "axis") == F.Word("none")
    assert value(stop, "watch") == F.Reference("watch", "landing")


def test_w4_default_records_are_those_the_built_rows_give():
    form = lower.lower(W4, file=FILE)
    assert [(d.construct, d.slot) for d in form.defaults] == [("axes", "axes"), ("integrator", "integrator")]
    assert form.defaults[0].value == F.Count(1) and form.defaults[0].assumption == "A1.14"
    assert form.defaults[1].value == F.Word("explicit euler") and form.defaults[1].assumption == "A5.7"


def test_w4_watches_and_the_form_round_trip():
    form = lower.lower(W4, file=FILE)
    assert form.watches == (F.Watch("landing", 3),)
    assert form.axes == 1 and form.tier.stated == "0"
    assert F.form_from_json(F.form_to_json(form)) == form


# ---- the phases and the stable order (I3, D9) -----------------------------------------------------------------------


def test_a_force_written_above_its_body_is_made_after_the_body(tmp_path):
    table = table_with(tmp_path, PUSH_ROW)
    program = HEADER + "push Ball by 2.0 m/s\nbody Ball\n  x 0 m\n  mass 1 kg\n"
    assert methods(program, table) == ["add_body", "set_force"]


def test_a_row_with_built_false_gives_E224(tmp_path):
    table = table_with(tmp_path, SHOVE_ROW)
    program = HEADER + "body Ball\n  x 0 m\n  mass 1 kg\nshove Ball by 2.0 m/s\n"
    with pytest.raises(lower.LowerError) as raised:
        lower.lower(program, file=FILE, table=table)
    assert [e.code for e in raised.value.errors] == ["E224"]
    assert raised.value.errors[0].message == "shove is in the language, and its lowering is not built"


def test_the_program_order_breaks_ties_within_a_phase():
    early = HEADER + "step 1 ms\nplanet earth\nbody Ball\n  x 0 m\n  mass 1 kg\n"
    late = HEADER + "planet earth\nstep 1 ms\nbody Ball\n  mass 1 kg\n  x 0 m\n"
    assert methods(early) == ["set_step_size", "set_planet", "add_body"]
    assert methods(late) == ["set_planet", "set_step_size", "add_body"]


def test_lines_in_any_order_across_phases_lower_to_one_list():
    a = HEADER + "body Ball\n  mass 1 kg\n  x 0 m\nstep 1 ms\n"
    b = HEADER + "step 1 ms\nbody Ball\n  x 0 m\n  mass 1 kg\n"

    def shape(calls):  # the calls without their spans, which name the lines
        return [(c.method, c.phase, c.word, {k: a.value for k, a in c.args.items()}) for c in calls]

    assert shape(lower.lower(a, file=FILE).calls) == shape(lower.lower(b, file=FILE).calls)


# ---- the conditions (W2, K1, K2, K3) --------------------------------------------------------------------------------


def test_set_axes_is_made_only_where_the_count_is_not_one():
    assert "set_axes" not in methods(HEADER + "axes 1\nbody Ball\n  mass 1 kg\n  x 0 m\n")
    calls = calls_of(HEADER + "axes 2\nbody Ball\n  mass 1 kg\n  x (0 m, 0 m)\n")
    axes = [c for c in calls if c.method == "set_axes"]
    assert len(axes) == 1 and axes[0].phase == 2 and value(axes[0], "axes") == F.Count(2)


def test_add_object_is_made_for_a_body_with_none_of_mass_gm_or_rate():
    assert methods(HEADER + "body Ball\n  x 0 m\n") == ["add_object"]
    assert methods(HEADER + "body Ball\n  mass 1 kg\n  x 0 m\n") == ["add_body"]
    assert methods(HEADER + "body Ball\n  rate 2 1/s\n  x 0 m\n") == ["add_rate_object"]


def test_planet_none_lowers_to_the_words_none():
    calls = [c for c in calls_of(HEADER + "planet none\n") if c.method == "set_planet"]
    assert [value(c, "planet") for c in calls] == [F.Word("none")]


def test_a_path_is_made_by_its_builder_with_the_builder_arguments():
    text = HEADER + """path Stone
  kind circle
  centre (0.0, 0.0) m
  radius 2.0 m
  phase 0.0 rad
  rate 3.0 rad/s
"""
    form = lower.lower(text, file=FILE)
    (call,) = [c for c in form.calls if c.method == "add_path"]
    assert call.method == "add_path"
    built = value(call, "path")
    assert isinstance(built, F.Build)
    assert built.builder == "physics.kinematics.curvilinear.circle"
    assert set(built.args) == {"centre", "radius", "phase", "rate", "rate_change"}
    assert built.args["rate_change"] == F.QuantityValue(0.0, 0.0, 0.0, (0, -2, 0, 0, 0), 1)  # zero, S36 (K3)
    assert F.form_from_json(F.form_to_json(form)) == form


# ---- the corpus of Tiers 0 and 1 -------------------------------------------------------------------------------------

# The corpus files the checker refuses, each with its cause (B23's report). Ten write a bare number in an angle slot
# (`phase 0.0`, `phase -1.5707963267948966`), which D6 and S11 read as a number with no unit, so E401 stands; the
# spec's own tier 1 example writes it the same way (tables/constructs/tier01.toml). S_BEND writes rad/m in the 1/m slot
# of `wavenumber`, which is a different angle exponent (k = 1 against 0). The corpus is the owner's to correct.
_BARE_ANGLE = ("a bare number in an angle slot is E401 (D6, S11); the corpus writes `phase` as a bare number "
               "(B23's report)")
KNOWN = {
    "ACCELERATION_OFF_CENTRE.scene": _BARE_ANGLE,
    "CAR_THROUGH_A_BEND.scene": _BARE_ANGLE,
    "HUYGENS_CENTRIFUGA.scene": _BARE_ANGLE,
    "HUYGENS_THEOREMS_ON_CIRCLES.scene": _BARE_ANGLE,
    "MOON_CENTRIPETAL.scene": _BARE_ANGLE,
    "MOON_CENTRIPETAL_AS_NEWTON.scene": _BARE_ANGLE,
    "TAXICAB_CIRCLE.scene": _BARE_ANGLE,
    "UNIFORM_CIRCLE.scene": _BARE_ANGLE,
    "WHEEL_SPUN_UP.scene": _BARE_ANGLE,
    "S_BEND.scene": "a rad/m value in the 1/m slot of wavenumber is E401 (D6: an angle exponent of 1 against 0)",
}


def _corpus_files():
    for tier in ("tier0", "tier1"):
        yield from sorted((CORPUS / tier).glob("*.scene"))


@pytest.mark.parametrize("path", list(_corpus_files()), ids=lambda p: f"{p.parent.name}/{p.name}")
def test_the_corpus_of_tiers_0_and_1_lowers(path):
    text = path.read_text(encoding="utf-8")
    try:
        form = lower.lower(text, file=path.name)
    except (lower.LowerError, lower.NotLowered) as failure:
        if path.name in KNOWN:
            pytest.xfail(KNOWN[path.name])
        raise AssertionError(str(failure)) from failure
    assert F.form_from_json(F.form_to_json(form)) == form


# ---- B23b: the tier letters, a bend's range, the includes and the sweeps (W1, W3) -----------------------------------

def test_a_tier_with_a_letter_lowers_to_its_label():
    form = lower.lower('language 1\nscene "Example"\ntier 11a\nstop at 1 s\n', file=FILE)
    assert form.tier.stated == "11a" and form.tier.needed == "0"


def test_a_tier_needed_with_a_letter_is_its_label():
    text = 'language 1\nscene "Example"\ntier 11a\nbend A11.3 0.1\nstop at 1 s\n'
    form = lower.lower(text, file=FILE)
    assert form.tier.needed == "11a" and form.tier.stated == "11a"


def test_a_bend_with_a_range_lowers_to_a_pair_of_quantities():
    text = 'language 1\nscene "Example"\ntier 7\nbend A7.6 0 to 2\nstop at 1 s\n'
    form = lower.lower(text, file=FILE)
    (bend,) = [c for c in form.calls if c.method == "bend"]
    pair = value(bend, "value")
    assert isinstance(pair, F.Pair)
    assert pair.low.value == 0.0 and pair.high.value == 2.0
    assert pair.low.dimension == (0, 0, 0, 0, 0) and pair.low.angle == 0
    assert bend.phase == 1 and value(bend, "assumption_id") == F.Text("A7.6")
    assert F.form_from_json(F.form_to_json(form)) == form


PARTS = FIXTURES / "parts"  # worlds/scene.lock and worlds/parts/earth.scene, the hash that matches (S45)


def test_an_include_lowers_the_part_in_place_with_its_binding():
    text = 'language 1\nscene "Example"\ninclude earth with place = (1.5e11, 0) m\nstop at 1 s\n'
    form = lower.lower(text, file=FILE, folder=PARTS, root=PARTS)
    (body,) = [c for c in form.calls if c.method == "add_body"]
    assert value(body, "name") == F.Text("Earth")
    assert body.args["x"].cause == "place"
    assert value(body, "x").components[0].value == 1.5e11
    assert [p.name for p in form.params] == ["place", "radius"]
    assert F.form_from_json(F.form_to_json(form)) == form


def test_an_include_whose_hash_is_not_pinned_gives_E702_before_any_lowering():
    text = 'language 1\nscene "Example"\ninclude earth\nstop at 1 s\n'
    with pytest.raises(lower.LowerError) as raised:
        lower.lower(text, file=FILE, folder=FIXTURES / "E702" / "worlds", root=FIXTURES / "E702")
    assert [e.code for e in raised.value.errors] == ["E702"]


def test_a_program_with_a_sweep_lowers_to_one_form_per_member():
    text = ('language 1\nscene "Example"\naxes 2\nparam elevation = 45 deg in [10 deg, 80 deg]\n'
            'sweep elevation over 10 deg to 30 deg by 10 deg\nbody Ball\n  mass 1 kg\n  x (0 m, 0 m)\n'
            '  v polar(20 m/s, elevation)\nstop at 1 s\n')
    members = lower.lower_family(text, file="program.scene")
    assert [key for key, _ in members] == [
        "program[elevation=10 deg]", "program[elevation=20 deg]", "program[elevation=30 deg]"]
    angles = [form.member["elevation"].value for _, form in members]
    assert angles == pytest.approx([math.radians(d) for d in (10, 20, 30)], rel=1e-15)
    speeds = [value([c for c in form.calls if c.method == "add_body"][0], "v").components[0].value
              for _, form in members]
    assert speeds == pytest.approx([20 * math.cos(math.radians(d)) for d in (10, 20, 30)])
    assert all(c.args["v"].cause == "polar(20 m/s, elevation)" for _, form in members
               for c in form.calls if c.method == "add_body")
    assert all(F.form_from_json(F.form_to_json(form)) == form for _, form in members)


def test_lower_names_lower_family_for_a_program_with_a_sweep():
    text = ('language 1\nscene "Example"\nparam gap = 1 m in [0 m, 2 m]\nsweep gap over 0 m to 2 m by 1 m\n'
            'stop at 1 s\n')
    with pytest.raises(ValueError, match="lower_family"):
        lower.lower(text, file=FILE)
