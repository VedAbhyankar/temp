"""The intermediate form (language_spec.md section 6, I1 to I5; build sprint B13).

The call of I5's example prints as I5 gives it (parsed JSON equal, keys in order), and every form round-trips through
JSON unchanged, bit for bit for its binary64 numbers. Forms with questions wait for B25.
"""

import ast
import json
import math
import random
import struct
import sys
from pathlib import Path

import pytest

from mathematics.quantity import Quantity
from simulation.language_next import form as F

ROOT = Path(__file__).resolve().parents[1]
SHA = "a" * 64

# I5's example, verbatim, with the key "word" the ruling of origin/language/next added.
I5_EXAMPLE = """
{"method": "add_body", "phase": 3, "word": "body", "span": "drop.scene:6:1-9",
 "args": {"name": {"value": {"text": "Ball"}},
          "x": {"value": {"quantity": ["20.0", "20.0", "20.0"], "dimension": [1, 0, 0, 0, 0], "angle": 0},
                "cause": "20 m", "span": "drop.scene:7:5-8"},
          "v": {"value": {"quantity": ["0.0", "0.0", "0.0"], "dimension": [1, -1, 0, 0, 0], "angle": 0},
                "cause": null, "default": 3},
          "mass": {"value": {"quantity": ["0.5", "0.5", "0.5"], "dimension": [0, 0, 1, 0, 0], "angle": 0},
                   "cause": "0.5 kg", "span": "drop.scene:8:8-13"}}}
"""


def example_call():
    return F.Call(
        method="add_body",
        phase=3,
        word="body",
        span="drop.scene:6:1-9",
        args={
            "name": F.Argument(F.Text("Ball")),
            "x": F.Argument(F.QuantityValue(20.0, 20.0, 20.0, (1, 0, 0, 0, 0), 0), cause="20 m",
                            span="drop.scene:7:5-8"),
            "v": F.Argument(F.QuantityValue(0.0, 0.0, 0.0, (1, -1, 0, 0, 0), 0), cause=None, default=3),
            "mass": F.Argument(F.QuantityValue(0.5, 0.5, 0.5, (0, 0, 1, 0, 0), 0), cause="0.5 kg",
                               span="drop.scene:8:8-13"),
        },
    )


def example_form():
    """A whole form that uses every kind of value and field, with no questions (B25 writes those)."""
    ball = F.QuantityValue(20.0, 19.5, 20.5, (1, 0, 0, 0, 0), 0)
    return F.Form(
        source=F.Source("drop.scene", SHA, parts=(F.Source("parts/earth.scene", "b" * 64),)),
        header={
            "description": F.Text("One drop, from 20 m"),
            "follow": F.Reference("body", "Ball"),
            "view": F.Word("vertical"),
            "show": (F.Word("position"), F.Word("velocity")),
            "steps": (F.QuantityValue(0.01, 0.01, 0.01, (0, 1, 0, 0, 0), 0),),
            "stacked": F.Switch(True),
        },
        tier=F.Tier(stated="0", needed="0", uses=(F.TierUse("spring", "drop.scene:9:1-20", "5", "A5.1"),)),
        axes=2,
        params=(F.Param("height", ball, "20 m +- 0.5 m"),),
        member={"height": F.QuantityValue(20.0, 20.0, 20.0, (1, 0, 0, 0, 0), 0)},
        calls=(
            example_call(),
            F.Call("schedule_force", 5, "force", "drop.scene:10:1-30", {
                "object_id": F.Argument(F.Reference("body", "Ball")),
                "time": F.Argument(F.QuantityValue(0.0, 0.0, 0.0, (0, 1, 0, 0, 0), 0), cause="0 s", span="drop.scene:10:14-17"),
                "force": F.Argument(F.Vector((
                    F.QuantityValue(0.0, 0.0, 0.0, (0, 0, 1, 0, -2), 0),
                    F.QuantityValue(-1.5, -1.5, -1.5, (0, 0, 1, 0, -2), 0),
                ))),
            }),
            F.Call("set_axes", 2, "axes", "drop.scene:3:1-8", {
                "count": F.Argument(F.Count(2)),
            }),
            F.Call("watch_position", 5, "watch", "drop.scene:11:1-25", {
                "name": F.Argument(F.Text("landing")),
                "record": F.Argument(F.Record("moon.mass", "lunar mass", F.QuantityValue(
                    7.342e22, 7.3409999999999995e22, 7.342000000000001e22, (0, 0, 1, 0, 0), 0))),
            }),
        ),
        watches=(F.Watch("landing", 3),),
        defaults=(F.Default("body", "v", F.QuantityValue(0.0, 0.0, 0.0, (1, -1, 0, 0, 0), 0), "A0.1",
                            "the body starts at rest"),),
    )


def _bits(x):
    return struct.pack(">d", x)


# --- I5: the call of the example ------------------------------------------------------------------------------------


def test_i5_call_prints_as_the_example():
    printed = json.loads(F.call_to_json(example_call()))
    assert printed == json.loads(I5_EXAMPLE)


def test_i5_call_keys_are_in_the_ruled_order():
    printed = json.loads(F.call_to_json(example_call()))
    assert list(printed) == ["method", "phase", "word", "span", "args"]
    assert list(printed["args"]) == ["name", "x", "v", "mass"]


def test_i5_call_reads_back_as_the_example():
    assert F.decode_call(json.loads(I5_EXAMPLE)) == example_call()


def test_i5_quantities_are_repr_strings():
    printed = json.loads(F.call_to_json(example_call()))
    assert printed["args"]["x"]["value"]["quantity"] == ["20.0", "20.0", "20.0"]
    assert printed["args"]["mass"]["value"]["quantity"] == ["0.5", "0.5", "0.5"]


def test_i5_default_argument_has_null_cause_and_default_index():
    printed = json.loads(F.call_to_json(example_call()))
    assert printed["args"]["v"] == {"value": {"quantity": ["0.0", "0.0", "0.0"], "dimension": [1, -1, 0, 0, 0],
                                              "angle": 0}, "cause": None, "default": 3}


def test_i5_name_argument_has_no_cause_key():
    printed = json.loads(F.call_to_json(example_call()))
    assert printed["args"]["name"] == {"value": {"text": "Ball"}}


# --- round trips of whole forms ------------------------------------------------------------------------------------


@pytest.mark.parametrize("indent", [None, 2])
def test_every_form_round_trips_through_json_unchanged(indent):
    f = example_form()
    text = F.form_to_json(f, indent=indent)
    back = F.form_from_json(text)
    assert back == f
    assert F.form_to_json(back, indent=indent) == text


def test_the_empty_form_round_trips():
    f = F.Form(source=F.Source("empty.scene", SHA))
    text = F.form_to_json(f)
    assert F.form_from_json(text) == f
    assert F.form_to_json(F.form_from_json(text)) == text


def test_form_keys_are_in_the_order_of_i1():
    obj = json.loads(F.form_to_json(example_form()))
    assert list(obj) == ["version", "source", "header", "tier", "axes", "params", "member", "calls", "watches",
                         "questions", "defaults"]
    assert obj["version"] == 1


def test_the_form_is_equal_when_its_parsed_json_is_equal():
    text = F.form_to_json(example_form())
    spaced = F.form_to_json(example_form(), indent=2)
    assert json.loads(text) == json.loads(spaced)
    assert F.form_from_json(spaced) == F.form_from_json(text)


@pytest.mark.parametrize("value", [
    F.Text("Ball"),
    F.Count(0),
    F.Count(-3),
    F.Switch(True),
    F.Switch(False),
    F.Word("velocity verlet"),
    F.Reference("body", "Ball"),
    F.Vector((F.QuantityValue(1.0, 1.0, 1.0, (1, 0, 0, 0, 0), 0),)),
    F.Record("dataset.key", "label", F.QuantityValue(3.0, 2.0, 4.0, (0, 0, 1, 0, 0), 1)),
    F.QuantityValue(-0.0, -0.0, 0.0, (1, -1, 0, 0, 0), -2),
    F.QuantityValue(0.1, 0.09999999999999999, 0.10000000000000002, (0, 0, 0, 0, 0), 0),
])
def test_every_kind_of_value_round_trips(value):
    text = json.dumps(F.encode_value(value))
    assert F.decode_value(json.loads(text)) == value
    assert json.dumps(F.encode_value(F.decode_value(json.loads(text)))) == text


# --- exactness: binary64 numbers round-trip bit for bit ----------------------------------------------------------


def _random_finite_doubles(count, seed):
    rng = random.Random(seed)
    out = []
    while len(out) < count:
        x = struct.unpack(">d", rng.getrandbits(64).to_bytes(8, "big"))[0]
        if math.isfinite(x):
            out.append(x)
    return out


SPECIAL = [0.0, -0.0, 5e-324, -5e-324, 2.2250738585072014e-308, sys.float_info.max, -sys.float_info.max,
           0.1, 0.3, 1.0 / 3.0, 9.81, 1.5e-300]


@pytest.mark.parametrize("x", SPECIAL + _random_finite_doubles(400, seed=13))
def test_a_quantity_round_trips_bit_for_bit(x):
    lower = math.nextafter(x, -math.inf)
    upper = math.nextafter(x, math.inf)
    if not math.isfinite(upper):
        upper = x
    if not math.isfinite(lower):
        lower = x
    q = F.QuantityValue(x, lower, upper, (1, -1, 0, 0, 0), 0)
    text = F.form_to_json(F.Form(source=F.Source("bits.scene", SHA), defaults=(
        F.Default("body", "x", q, "A0.1", "bits"),)))
    back = F.form_from_json(text).defaults[0].value
    assert _bits(back.value) == _bits(x)
    assert _bits(back.lower) == _bits(lower)
    assert _bits(back.upper) == _bits(upper)


def test_the_engine_quantity_is_the_same_three_numbers():
    q = F.QuantityValue(20.0, 19.5, 20.5, (1, 0, 0, 0, 0), 0)
    engine = q.to_quantity()
    assert isinstance(engine, Quantity)
    assert _bits(engine.value) == _bits(20.0)
    assert _bits(engine.lower) == _bits(19.5)
    assert _bits(engine.upper) == _bits(20.5)
    assert (engine.dimension.length, engine.dimension.time, engine.dimension.mass,
            engine.dimension.temperature, engine.dimension.current) == (1, 0, 0, 0, 0)


def test_a_quantity_outside_its_ends_is_refused():
    with pytest.raises(ValueError):
        F.QuantityValue(21.0, 19.5, 20.5, (1, 0, 0, 0, 0), 0)


def test_a_nonfinite_end_is_refused():
    with pytest.raises(ValueError):
        F.QuantityValue(1.0, 1.0, math.inf, (0, 0, 0, 0, 0), 0)


# --- refusals of the reader --------------------------------------------------------------------------------------


@pytest.mark.parametrize("span", ["drop.scene:6:9-1", "drop.scene:0:1-2", "no span here", "x:1:1"])
def test_a_bad_span_is_refused(span):
    with pytest.raises(ValueError):
        F.Call("add_body", 3, "body", span, {})


def test_a_bad_hash_is_refused():
    with pytest.raises(ValueError):
        F.Source("drop.scene", "ABC")


def test_a_phase_outside_one_to_six_is_refused():
    with pytest.raises(ValueError):
        F.Call("add_body", 7, "body", "drop.scene:6:1-9", {})


def test_a_quantity_written_as_a_number_is_refused():
    bad = json.loads(I5_EXAMPLE)
    bad["args"]["x"]["value"]["quantity"] = [20.0, 20.0, 20.0]
    with pytest.raises(ValueError):
        F.decode_call(bad)


def test_an_unknown_key_in_a_call_is_refused():
    bad = json.loads(I5_EXAMPLE)
    bad["extra"] = 1
    with pytest.raises(ValueError):
        F.decode_call(bad)


def test_a_missing_key_in_a_form_is_refused():
    obj = json.loads(F.form_to_json(example_form()))
    del obj["axes"]
    with pytest.raises(ValueError):
        F.decode_form(obj)


def test_another_version_is_refused():
    obj = json.loads(F.form_to_json(example_form()))
    obj["version"] = 2
    with pytest.raises(ValueError):
        F.decode_form(obj)


def test_questions_wait_for_b25():
    with pytest.raises(ValueError):
        F.Form(source=F.Source("q.scene", SHA), questions=({"ask": "x"},))


def test_a_switch_other_than_on_or_off_is_refused():
    with pytest.raises(ValueError):
        F.decode_value({"switch": "maybe"})


# --- the module's own rules ------------------------------------------------------------------------------------


def test_form_imports_no_scene_and_no_physics():
    tree = ast.parse((ROOT / "simulation" / "language_next" / "form.py").read_text(encoding="utf-8"))
    names = set()
    for node in ast.walk(tree):
        if isinstance(node, ast.Import):
            names.update(a.name for a in node.names)
        elif isinstance(node, ast.ImportFrom):
            names.add(node.module)
    assert names <= {"json", "math", "re", "dataclasses", "mathematics.quantity"}


def test_the_package_docstring_names_form_py():
    import simulation.language_next as pkg

    assert "form.py" in pkg.__doc__
