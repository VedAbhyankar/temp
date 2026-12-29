"""The ends form `LOW to HIGH UNIT` (the ruling of parity cause B, docs/project/plans/language_spec.md section 12.5).

Each end is the binary64 nearest its own decimal, with no widening; the value is the nearest midpoint of the ends; the
printer writes a range by its ends, so that read(print(x)) == x bit for bit. The ends form is a value of a slot, read
through the lowering, so each test reads a path's slot of a program.
"""

from types import SimpleNamespace

from mathematics.core.quantity import Dimension
from simulation.language.checker import check
from simulation.language.lowering import lower
from simulation.language.frontend import parser, printer

PROGRAM = """scene "ends"
axes 2
tier 1
step 0.001 s
path Valve
  kind circle
  centre (0.0, 0.0) m
  radius {radius}
  rate {rate}
stop at 0.5 s
"""


def _slot(text, slot):
    """The value (value, lower, upper) of a path's circle slot written as `text`, read by the lowering."""
    radius, rate = ("1.0 m", "2.0 rad/s")
    if slot == "radius":
        radius = text
    else:
        rate = text
    form = lower.lower(PROGRAM.format(radius=radius, rate=rate), file="ends.scene")
    path = next(c for c in form.calls if c.method == "add_path").args["path"].value
    value = path.args[slot]
    return value.value, value.lower, value.upper


def _printed(value, lower_end, upper_end, dimension, angle=0):
    shown = SimpleNamespace(lower=lower_end, value=value, upper=upper_end, dimension=dimension, angle=angle)
    return printer._Writer.value(printer._Writer.__new__(printer._Writer), shown)


def test_the_ends_form_reads_each_end_as_the_binary64_nearest_its_decimal():
    value, lower_end, upper_end = _slot("1.0 to 1.5 m", "radius")
    assert (lower_end, upper_end) == (1.0, 1.5)
    assert value == 1.25  # the binary64 nearest the exact midpoint of the ends


def test_a_range_written_by_its_ends_keeps_an_asymmetric_value_bit_for_bit():
    # the Moon's rate of MOON_CENTRIPETAL: its ends lie 1.8e-17 apart from any symmetric range about its value
    value = float.fromhex("0x1.653f2b37f68e4p-19")
    lower_end = float.fromhex("0x1.653f005f5c839p-19")
    upper_end = float.fromhex("0x1.653f56109098fp-19")
    text = _printed(value, lower_end, upper_end, Dimension(time=-1), angle=1)
    read = _slot(text, "rate")
    assert read == (value, lower_end, upper_end)


def test_a_range_whose_value_is_the_midpoint_prints_its_ends_in_brackets():
    text = _printed(1.25, 1.0, 1.5, Dimension(length=1))
    assert text == "1.25 m (1.0 to 1.5)"
    assert _slot(text, "radius") == (1.25, 1.0, 1.5)


def test_a_backwards_range_is_refused_with_E427_at_the_slot():
    text = PROGRAM.format(radius="1.5 to 1.0 m", rate="2.0 rad/s")
    parsed = parser.parse_program(text, path="backwards.scene")
    result = check.check(parsed.tree, file="backwards.scene", source=text)
    assert [e.code for e in result.errors if e.code != "E604"] == ["E427"]
