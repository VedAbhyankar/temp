"""The params, the sweeps and the parts (sprint B21, docs/project/plans/language_spec.md section 12.2): S40 to S47 and W1,
and E701 to E705, E731 to E736 at their spans with the words of the error table. A sweep's members are exact decimals
(S42); the product of the sweeps is at most 1000 (S43, D21); a part is read and its hash checked against the lock
(S45, D20). The golden cases of these codes (Q3) give their `.out` files; a case whose program needs a part the
compiler does not yet check, or a line the spec's example shortens, is a strict xfail with its reason.
"""

from __future__ import annotations

import hashlib
from fractions import Fraction
from pathlib import Path

import pytest

from simulation.language_next import errors, expand

ROOT = Path(__file__).resolve().parents[1]
GOLDEN = ROOT / "tests" / "language" / "golden"
FIXTURES = ROOT / "tests" / "language" / "fixtures"
HEADER = 'language 1\nscene "Example"\n'
PROGRAM = "program.scene"
PARAM = "param elevation = 45 deg in [10 deg, 80 deg]\n"

# The fixture each golden case of a part code needs (Q3, item 2): its own part and lock, or the shared part of `parts`.
FIXTURE_FOR = {"E701": "E701", "E702": "E702", "E705": "E705"}
# The golden cases whose output is not yet reachable, with the reason (strict xfail).
XFAIL = {
    "E734_sweep_end": "the spec's example opens with `...` (line 3), which the extraction drops, so the extracted "
    "program has its sweep on line 3 and the golden's line 4 cannot be reached; B16's fragment rule passes names, "
    "not lines (open point for the coordinator)",
    "E702_part_hash": "the spec's example shortens the two hashes and wraps the message; the golden text needs the "
    "fixture's own 64-digit hashes and the wrap, written by B31a",
    "E703_parts_cycle": "G3: a part includes no part in version 1, so the parser refuses the include in the part "
    "with E202 before E703 is reached; E703 is reached only when G3 is lifted",
}
PART_CODES = ("E701", "E702", "E703", "E704", "E705")
PARAM_CODES = ("E731", "E732", "E733", "E734", "E735", "E736")


def run(text, file=PROGRAM, root=None, folder=GOLDEN):
    return expand.expand(text, file=file, folder=folder, root=root)


def only(exp, code):
    matches = [e for e in exp.errors if e.code == code]
    assert len(matches) == 1, [e.code + " " + e.message for e in exp.errors]
    return matches[0]


def codes(exp):
    return [e.code for e in exp.errors]


def span_of(error):
    s = error.primary
    return (s.line, s.first, s.last)


def shown(exp):
    return [{name: w.show() for name, w in m.values.items()} for m in exp.members]


# ---- S40, E731: a param's value lies in its range ----------------------------------------------------------------------

def test_a_param_value_within_its_range_is_accepted():
    assert codes(run(HEADER + PARAM)) == []


def test_a_param_value_outside_its_range_is_E731_worded_as_the_spec_example():
    exp = run(HEADER + "param elevation = 85 deg in [10 deg, 80 deg]\n")
    error = only(exp, "E731")
    assert error.message == "elevation's value, 85 deg, lies outside its range, 10 deg to 80 deg."
    assert error.help == "give a value within the range, or widen the range."
    assert span_of(error) == (3, 19, 24)


def test_the_ends_of_a_param_range_are_included():
    assert codes(run(HEADER + "param elevation = 80 deg in [10 deg, 80 deg]\n")) == []
    assert codes(run(HEADER + "param elevation = 10 deg in [10 deg, 80 deg]\n")) == []


# ---- S41, E732: each member lies in the range ---------------------------------------------------------------------------

def test_a_list_member_outside_the_range_is_E732_at_the_member():
    exp = run(HEADER + PARAM + "sweep elevation over 10 deg, 90 deg\n")
    error = only(exp, "E732")
    assert error.message == "the member 90 deg lies outside elevation's range, 10 deg to 80 deg."
    assert span_of(error) == (4, 30, 35)


# ---- S42: a range's members are exact decimals --------------------------------------------------------------------------

def test_a_sweep_has_eight_members_that_are_exact_decimals():
    exp = run(HEADER + PARAM + "sweep elevation over 10 deg to 80 deg by 10 deg\n")
    assert codes(exp) == []
    assert shown(exp) == [{"elevation": f"{n} deg"} for n in range(10, 81, 10)]
    assert len(exp.members) == 8


def test_the_members_of_decimal_ends_are_exact_and_end_on_the_high_end():
    exp = run(HEADER + "param gap = 0.2 in [0, 0.3]\nsweep gap over 0 to 0.3 by 0.1\n")
    assert codes(exp) == []
    assert [m.values["gap"].text for m in exp.members] == ["0", "0.1", "0.2", "0.3"]
    assert [m.values["gap"].value for m in exp.members] == [Fraction(0), Fraction(1, 10), Fraction(2, 10),
                                                           Fraction(3, 10)]


def test_a_step_that_does_not_divide_the_span_is_E734_with_the_spec_message():
    exp = run(HEADER + PARAM + "sweep elevation over 10 deg to 80 deg by 15 deg\n")
    error = only(exp, "E734")
    assert error.message == ("10 deg to 80 deg by 15 deg does not end on 80 deg: (80 - 10) / 15 is 4.666...")
    assert error.help == ("choose a step that divides the span, such as 10 deg or 14 deg, or write the members as a "
                          "list.")
    assert span_of(error) == (4, 22, 47)
    assert exp.members == ()


def test_the_members_of_a_sweep_are_keyed_by_the_file_and_their_values():
    exp = run(HEADER + PARAM + "sweep elevation over 10 deg to 30 deg by 10 deg\n", file="LAUNCH_ANGLES.scene")
    assert [m.key for m in exp.members] == [
        "LAUNCH_ANGLES[elevation=10 deg]",
        "LAUNCH_ANGLES[elevation=20 deg]",
        "LAUNCH_ANGLES[elevation=30 deg]",
    ]


# ---- S43, E733, E735: the product, and one sweep to a param ------------------------------------------------------------

def test_a_product_of_exactly_1000_members_is_accepted():
    text = (HEADER + "param gap = 5 in [0, 99]\nparam rate = 5 in [0, 9]\n"
            "sweep gap over 0 to 99 by 1\nsweep rate over 0 to 9 by 1\n")
    exp = run(text)
    assert codes(exp) == []
    assert len(exp.members) == 1000


def test_a_product_above_1000_is_E733_at_the_sweep_that_passes_the_bound():
    exp = run(HEADER + "param gap = 5 in [0, 31]\nparam rate = 5 in [0, 31]\n"
              "sweep gap over 0 to 31 by 1\nsweep rate over 0 to 31 by 1\n")
    error = only(exp, "E733")
    assert error.message == "the sweeps give 1024 members, above 1000."
    assert span_of(error) == (6, 7, 10)
    assert exp.members == ()


def test_the_first_sweep_varies_slowest_in_the_family():
    text = (HEADER + "param gap = 0 in [0, 1]\nparam rate = 0 in [0, 1]\n"
            "sweep gap over 0 to 1 by 1\nsweep rate over 0 to 1 by 1\n")
    assert [m.key for m in run(text, file="GRID.scene").members] == [
        "GRID[gap=0, rate=0]", "GRID[gap=0, rate=1]", "GRID[gap=1, rate=0]", "GRID[gap=1, rate=1]"]


def test_a_param_swept_twice_is_E735_with_the_first_sweep_as_a_secondary_span():
    exp = run(HEADER + PARAM + "sweep elevation over 10 deg to 80 deg by 10 deg\nsweep elevation over 20 deg, 30 deg\n")
    error = only(exp, "E735")
    assert error.message == "elevation is swept twice."
    assert span_of(error) == (5, 7, 15)
    assert [(s.line, s.first, s.last, s.label) for s in error.secondary] == [
        (4, 7, 15, "the first sweep of elevation")]


# ---- S27, E736: a swept param cannot be searched -----------------------------------------------------------------------

def test_a_swept_param_cannot_be_searched_by_find_E736():
    exp = run(HEADER + PARAM + "sweep elevation over 10 deg to 80 deg by 10 deg\n"
              "find elevation where 45 deg = 45 deg within 1 deg\n")
    error = only(exp, "E736")
    assert error.message == "find searches elevation, which a sweep varies."  # the table's template (E1, B23)
    assert error.help == "find over a param no sweep varies."
    assert span_of(error) == (5, 6, 14)


# ---- S44 to S46: parts, their bindings, and the lock ------------------------------------------------------------------

def test_a_part_is_read_and_its_hash_is_checked_against_the_lock():
    exp = run(HEADER + "include earth\n", root=FIXTURES / "parts")
    assert codes(exp) == []
    assert len(exp.statements) == 3  # the part's two params and its body, the include replaced by them (S44)


def test_a_part_whose_hash_differs_from_its_pin_is_E702_with_both_hashes():
    root = FIXTURES / "E702"
    exp = run(HEADER + "include earth\n", root=root)
    error = only(exp, "E702")
    part = (root / "worlds" / "parts" / "earth.scene").read_bytes()
    pinned = (root / "worlds" / "scene.lock").read_text().split("sha256:")[1].strip()
    assert error.message.startswith("the part worlds/parts/earth.scene hashes to ")
    assert expand.abbreviate(expand.part_hash(part)) in error.message
    assert expand.abbreviate(pinned) in error.message
    assert span_of(error) == (3, 9, 13)
    assert exp.statements == ()


def test_a_part_with_no_entry_in_the_lock_is_E705():
    exp = run(HEADER + "include moon\n", root=FIXTURES / "E705")
    error = only(exp, "E705")
    assert error.message == "the part worlds/parts/moon.scene has no entry in worlds/scene.lock."
    assert span_of(error) == (3, 9, 12)


def test_a_part_neither_in_the_folder_nor_in_worlds_parts_is_E701():
    exp = run(HEADER + "include nowhere\n", root=FIXTURES / "E701")
    error = only(exp, "E701")
    assert error.message == "no part nowhere.scene in this file's folder or in worlds/parts/."
    assert span_of(error) == (3, 9, 15)


def test_a_binding_names_a_param_of_the_part_E704():
    exp = run(HEADER + "include earth with mass = 5 kg\n", root=FIXTURES / "parts")
    error = only(exp, "E704")
    assert error.message == "earth has no param mass."
    assert span_of(error) == (3, 20, 23)


def test_a_binding_outside_the_part_param_range_is_E731():
    exp = run(HEADER + "include earth with radius = 8000 km\n", root=FIXTURES / "parts")
    error = only(exp, "E731")
    assert error.message == "radius's value, 8000 km, lies outside its range, 6000 km to 7000 km."
    assert span_of(error) == (3, 29, 35)


def test_a_binding_within_the_range_takes_the_param_value():
    exp = run(HEADER + "include earth with radius = 6500 km\n", root=FIXTURES / "parts")
    assert codes(exp) == []
    radius = [s for s in exp.statements if getattr(s, "name", None) and s.name.text == "radius"]
    assert len(radius) == 1
    assert radius[0].value.span.start_col == 29 and radius[0].value.span.end_col == 35


def test_a_part_with_a_cycle_is_E703_only_on_the_graph():
    assert expand.cycle({"a": ["b"], "b": ["a"]}) == ("a", "b", "a")
    assert expand.cycle({"a": ["b"], "b": []}) is None


# ---- the lock and the arithmetic of the hashes --------------------------------------------------------------------------

def test_the_part_hash_is_sha256_of_the_bytes_with_the_fips_vector():
    assert expand.part_hash(b"abc") == ("ba7816bf8f01cfea414140de5dae2223b00361a396177a9cb410ff61f20015ad")
    assert expand.part_hash(b"abc") == hashlib.sha256(b"abc").hexdigest()


def test_the_lock_file_maps_each_part_to_its_hash_and_skips_comments():
    text = "# a comment\nworlds/parts/earth.scene sha256:" + "ab" * 32 + "\n"
    assert expand.read_lock(text) == {"worlds/parts/earth.scene": "ab" * 32}


def test_a_lock_line_without_a_sha256_hash_is_refused():
    with pytest.raises(ValueError):
        expand.read_lock("worlds/parts/earth.scene md5:abcd\n")


def test_a_decimal_is_written_exactly_or_refused():
    assert expand.decimal_text(Fraction(7, 4)) == "1.75"
    assert expand.decimal_text(Fraction(1, 8)) == "0.125"
    assert expand.decimal_text(Fraction(-30)) == "-30"
    with pytest.raises(ValueError):
        expand.decimal_text(Fraction(1, 3))


# ---- the golden cases of the part and param codes (Q3) ----------------------------------------------------------------

def _golden_cases():
    cases = []
    for path in sorted(GOLDEN.glob("E*.scene")):
        code = path.name[:4]
        if code not in PART_CODES + PARAM_CODES:
            continue
        marks = [pytest.mark.xfail(strict=True, reason=XFAIL[path.stem])] if path.stem in XFAIL else []
        cases.append(pytest.param(path, marks=marks, id=path.stem))
    return cases


@pytest.mark.parametrize("path", _golden_cases())
def test_each_golden_case_gives_its_out_file(path):
    code = path.name[:4]
    root = FIXTURES / FIXTURE_FOR.get(code, "parts")
    exp = run(path.read_text(encoding="utf-8"), file=path.name, root=root, folder=GOLDEN)
    text = errors.format_report(exp.errors, exp.sources)
    expected = path.with_suffix(".out").read_text(encoding="utf-8")
    assert (text + "\n" if text else "") == expected
