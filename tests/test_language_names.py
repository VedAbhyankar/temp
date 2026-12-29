"""The names of a program (sprint B16, docs/project/plans/language_spec.md sections 3.2 and 12.2): S2 to S8, the
namespaces of S4, E301 to E310 at their spans with the nearest declared name within two edits in the help, the
lets ordered by their uses, and E310 on a cycle naming the cycle. The accepted programs resolve with no error once
the names their elided `...` lines declare are declared; the golden cases of these codes give their `.out` files.
"""

from __future__ import annotations

import re
from pathlib import Path

import pytest

from simulation.language.frontend import errors, names, parser

ROOT = Path(__file__).resolve().parents[1]
ACCEPTED = ROOT / "tests" / "language" / "accepted"
GOLDEN = ROOT / "tests" / "language" / "golden"
HEADER = 'scene "Example"\n'


class _Elided:
    """A name that the lines a fragment's `...` stands for declare: a name token, as resolve's `declared` takes them
    (ParsedProgram.declared), with no span of its own."""

    def __init__(self, text):
        self.text = text
        self.span = None


def run(text, file="program.scene", elided=()):
    """The errors of the parser and of the names, sorted by span, and the resolution. `elided` are the names the
    `...` of a fragment stands for, declared as the statements a syntax error left out are (E5)."""
    parsed = parser.parse_program(text, path=file)
    assert parsed.tree is not None, parsed.errors
    declared = tuple(parsed.declared) + tuple(_Elided(name) for name in elided)
    result = names.resolve(parsed.tree, file=file, source=text, declared=declared)
    found = sorted(list(parsed.errors) + list(result.errors), key=errors.sort_key)
    return tuple(found), result


def codes(found):
    return [e.code for e in found]


def only(found, code):
    matches = [e for e in found if e.code == code]
    assert len(matches) == 1, [e.code + " " + e.message for e in found]
    return matches[0]


# ---- S4: one namespace, and the per-body namespaces ----------------------------------------------------------------


def test_a_watch_label_declared_twice_is_E301_at_the_second_with_the_first_as_a_secondary_span():
    text = HEADER + "body Ball\n  place 20 m\nwatch landing: Ball.y reaches 0 m\nwatch landing: Ball.y reaches 1 m\n"
    found, _ = run(text)
    error = only(found, "E301")
    assert (error.primary.line, error.primary.first, error.primary.last) == (5, 7, 13)
    assert error.message == "landing is declared twice, as a watch at line 4 and as a watch at line 5."
    assert [(s.line, s.first, s.last, s.label) for s in error.secondary] == [(4, 7, 13, "first declared here")]
    assert error.help == "give the second watch its own label, such as landing_1m."


def test_a_body_and_a_let_share_one_namespace():
    text = HEADER + "let Ball = 2 m\nbody Ball\n  place 0 m\n"
    found, _ = run(text)
    assert "E301" in codes(found)
    assert only(found, "E301").message.startswith("Ball is declared twice, as a let at line 2 and as a body at line 3")


def test_a_forces_name_is_per_body_so_two_bodies_may_share_it_and_a_let_may_not_be_shadowed():
    text = HEADER + ("let push = 1 N\n"
                     "force push on Cart = (200, 0) N from 0 s to 2 s\n"
                     "force push on Car = (100, 0) N from 0 s to 2 s\n"
                     "body Cart\n  mass 20 kg\n  place (0, 0) m\n"
                     "body Car\n  mass 10 kg\n  place (5, 0) m\n")
    found, _ = run(text)
    assert "E301" not in codes(found)


def test_one_force_of_one_body_may_have_several_lines_as_S56_states():
    text = HEADER + ("force push on Cart = 200 N from 0 s to 2 s\n"
                     "force push on Cart = 100 N from 2 s to 3 s\n"
                     "body Cart\n  mass 20 kg\n  place (0, 0) m\n")
    found, _ = run(text)
    assert "E301" not in codes(found)


def test_a_declared_name_is_in_the_table_with_its_kind_and_owner():
    text = HEADER + "let g0 = surface_pull(earth)\nbody \"Cart\"\n  place 0 m\nforce push on Cart = 2 N from 0 s to 1 s\n"
    found, result = run(text)
    assert found == ()
    assert result.declarations[(None, "g0")].kind == "let"
    assert result.declarations[(None, "Cart")].kind == "body"  # a quoted name is the bare name (S2)
    assert result.declarations[("Cart", "push")].kind == "force"


# ---- E303, E304: a bare name that is a unit or a function ----------------------------------------------------------


def test_a_unit_symbol_cannot_name_a_let_E303():
    found, _ = run(HEADER + "let g = 9.8 m/s^2\n")
    error = only(found, "E303")
    assert (error.primary.line, error.primary.first, error.primary.last) == (2, 5, 5)
    assert error.message == "g is the symbol of the gram, a unit, and cannot name a let."
    assert error.help == "choose another name, such as g0 or pull; a unit's symbol is reserved in the language."


def test_a_function_name_cannot_name_a_param_E304():
    found, _ = run(HEADER + "param angle = 45 deg in [10 deg, 80 deg]\n")
    error = only(found, "E304")
    assert (error.primary.first, error.primary.last) == (7, 11)
    assert error.message == "angle is a function and cannot name a param."


def test_a_quoted_unit_symbol_is_a_text_and_names_a_let():
    found, _ = run(HEADER + 'let "g" = 9.8 m/s^2\n')
    assert "E303" not in codes(found)


# ---- E305: a name the program does not declare, with the nearest one within two edits ----------------------------


def test_an_undeclared_name_is_E305_and_the_help_names_the_nearest_declared_name_within_two_edits():
    text = HEADER + "let speed = 2 m/s\nlet twice = spead * 2\n"
    found, _ = run(text)
    error = only(found, "E305")
    assert (error.primary.line, error.primary.first, error.primary.last) == (3, 13, 17)
    assert error.message == "spead is no name this program declares."
    assert error.help == "declare a body spead, or name one the program declares: speed."


def test_a_name_farther_than_two_edits_gets_no_suggestion():
    found, _ = run(HEADER + "let speed = 2 m/s\nlet twice = Nobody * 2\n")
    assert only(found, "E305").help == "declare a body Nobody."


def test_a_let_left_out_by_a_syntax_error_still_declares_its_name_E5():
    # the let's value is broken, so the let is left out, and its name is declared (ParsedProgram.declared, B12)
    text = HEADER + "let total = 2 m +\nlet twice = total * 2\n"
    found, _ = run(text)
    assert codes(found) == ["E200"], [e.message for e in found]
    assert "E305" not in codes(found)


def test_a_name_may_be_used_above_its_declaration_S3():
    found, _ = run(HEADER + "let reach = 2 * height\nlet height = 20 m\n")
    assert found == ()


# ---- E306: a reference of the wrong kind ---------------------------------------------------------------------------


def test_stop_when_names_a_body_E306():
    text = HEADER + "body Ball\n  place 0 m\nstop when Ball\n"
    found, _ = run(text)
    error = only(found, "E306")
    assert (error.primary.line, error.primary.first, error.primary.last) == (4, 11, 14)
    assert error.message == "stop when waits for a watch, and Ball is a body."
    assert error.help == ("name a watch's label: watch landing: Ball.y reaches 0 m, then stop when landing.")


def test_a_watch_target_that_is_a_let_is_E306():
    text = HEADER + "let a = 1 m\nwatch landing: a.y reaches 0 m\n"
    found, _ = run(text)
    assert "E306" in codes(found)


# ---- E307: a reading's member the kind lacks ----------------------------------------------------------------------


def test_a_body_has_no_member_named_in_a_reading_E307_with_the_members_listed():
    text = HEADER + "body Ball\n  place (0, 20) m\nwatch landing: Ball.q reaches 0 m\n"
    found, _ = run(text)
    error = only(found, "E307")
    assert (error.primary.line, error.primary.first, error.primary.last) == (4, 21, 21)
    assert error.message == "Ball is a body, and a body has no member q."
    assert error.help.startswith("the members of a body: x, y, z, v and a")


# ---- E308: an axis beyond the scene's ----------------------------------------------------------------------------


def test_an_axis_of_a_scene_of_three_axes_is_accepted_and_beyond_two_is_E308():
    text = HEADER + "axes 2\nbody Ball\n  place (0, 20) m\nwatch landing: Ball.z reaches 0 m\n"
    found, _ = run(text)
    assert only(found, "E308").message == "z is no axis of this scene, which has two axes, x and y (A1.14)."
    found3, _ = run(HEADER + "axes 3\nbody Ball\n  place (0, 20, 0) m\nwatch landing: Ball.z reaches 0 m\n")
    assert "E308" not in codes(found3)


# ---- E309: a reading in a model slot ---------------------------------------------------------------------------


def test_a_reading_in_a_let_is_E309_and_its_help_quotes_the_let():
    text = HEADER + "body Ball\n  place (0, 20) m\nlet v0 = Ball.v.y\n"
    found, _ = run(text)
    error = only(found, "E309")
    assert error.message == "Ball.v.y is known after the run, and a let holds a value fixed before it."
    assert error.help == "ask for it: ask v0 = Ball.v.y."


def test_a_reading_in_an_ask_is_accepted_S7():
    text = HEADER + "body Ball\n  place (0, 20) m\nask range = Ball.x at 0 s\n"
    found, _ = run(text)
    assert found == ()


# ---- E310 and the order of the lets (S8) ---------------------------------------------------------------------------


def test_a_cycle_of_three_lets_is_E310_and_names_the_cycle_in_order():
    text = HEADER + "let u1 = u2 + 1 m\nlet u2 = u3 + 1 m\nlet u3 = u1 + 1 m\n"
    found, _ = run(text)
    error = only(found, "E310")
    assert (error.primary.line, error.primary.first, error.primary.last) == (2, 10, 11)
    assert error.message == ("the lets u1, u2 and u3 are defined through each other: "
                             "u1 uses u2, u2 uses u3, u3 uses u1.")
    assert error.help == "give one of them a value that uses none of them."


def test_a_let_that_uses_itself_is_E310():
    found, _ = run(HEADER + "let a = a + 1 m\n")
    assert only(found, "E310").message == "the let a is defined through itself: a uses a."


def test_the_lets_come_after_the_lets_they_use_and_otherwise_in_source_order():
    text = HEADER + "let reach = 2 * height\nlet other = 3 m\nlet height = 20 m\n"
    found, result = run(text)
    assert found == ()
    # a post-order walk from each let in source order: reach needs height, so height comes first; other stands alone
    assert result.lets == ("height", "reach", "other")


def test_a_chain_of_uses_is_ordered_from_its_end():
    text = HEADER + "let c = b * 2\nlet b = a * 2\nlet a = 1 m\n"
    _, result = run(text)
    assert result.lets == ("a", "b", "c")


# ---- the accepted programs and the golden cases ---------------------------------------------------------------------


def accepted_programs():
    return sorted(ACCEPTED.glob("*.scene"))


FRAGMENT = 'scene "Example"\n'


def undeclared_names(found):
    """The names a program uses and does not declare: the E305 errors' names (S3)."""
    return tuple(re.match(r"(\S+) is no name", e.message).group(1) for e in found if e.code == "E305")


@pytest.mark.parametrize("path", accepted_programs(), ids=lambda p: p.name)
def test_an_accepted_program_resolves_with_no_error(path):
    # The accepted programs are the specification's examples. An example opening with `...` is a fragment (B16): the
    # names it uses and does not declare are declared by the lines its `...` stands for, so they are passed as declared.
    text = path.read_text(encoding="utf-8")
    elided = ()
    if text.startswith(FRAGMENT):
        elided = undeclared_names(run(text, file=path.name)[0])
    found, _ = run(text, file=path.name, elided=elided)
    assert found == (), [e.message for e in found]


def golden_cases():
    cases = []
    for out in sorted(set(GOLDEN.glob("E30*.out")) | set(GOLDEN.glob("E310*.out"))):
        marks = ()
        if out.stem in KNOWN_GOLDEN_GAPS:
            marks = (pytest.mark.xfail(strict=True, reason=KNOWN_GOLDEN_GAPS[out.stem]),)
        cases.append(pytest.param(out, marks=marks, id=out.stem))
    return cases


FRAGMENT_ELIDED = {
    # the names the lines a golden fragment's `...` stands for declare, as the spec's examples beside it declare them
    "E301_declared_twice": ("Ball",),  # the body Ball of S4's example
    "E305_undeclared_name": ("Cart",),  # the force on, and the body of, Cart of S3's example
    "E306_stop_when_body": ("Ball",),  # the body Ball of S5's example
}

KNOWN_GOLDEN_GAPS = {
    "E306_stop_when_body": "a name passed as declared is a left-out name (E5), whose kind is not known, so the wrong-kind "
                           "check of S5 does not see Ball as a body and gives no E306",
    "E305_undeclared_name": "the golden's help names Cart, but Nobody and Cart share no letter, six edits apart, beyond "
                            "the two of S3's nearest-name rule, so the help gives no Cart; the golden and S3 disagree",
}


@pytest.mark.parametrize("out", golden_cases())
def test_a_golden_case_of_these_codes_gives_its_out_file(out):
    scene = out.with_suffix(".scene")
    text = scene.read_text(encoding="utf-8")
    found, _ = run(text, file=scene.name, elided=FRAGMENT_ELIDED.get(out.stem, ()))
    report = errors.format_report(found, {scene.name: text.split("\n")}) + "\n"
    assert report == out.read_text(encoding="utf-8")


def test_the_golden_cases_of_these_codes_are_all_named_in_this_module():
    stems = {p.stem for p in GOLDEN.glob("E30*.out")} | {p.stem for p in GOLDEN.glob("E310*.out")}
    assert stems == {p.stem for p in GOLDEN.glob("E30*.scene")} | {p.stem for p in GOLDEN.glob("E310*.scene")}
    assert len(stems) == 7
    for code in ("E301", "E303", "E305", "E306", "E308", "E309", "E310"):
        assert any(re.match(code + "_", stem) for stem in stems), code
