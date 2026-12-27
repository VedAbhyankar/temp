"""The language gaps the book's worlds found (docs/book/OUTLINE.md, Chapter 5, 2026-12-26), each a rule of
docs/language/specification.md checked on its semantics."""

from __future__ import annotations

from fractions import Fraction

from mathematics.quantity import Dimension
from simulation.language import parser, printer, tables
from tests.test_language_evaluate import contains, ev, quantity_of


def test_a_fraction_before_its_unit_is_one_quantity_rule_4_4a():
    """`1 / 6 s` is a sixth of a second; `3 * 1 / 6 s` three of them; a number after `/` divides what stands before."""
    sixth = quantity_of(ev("1 / 6 s"))
    assert sixth.dimension == Dimension(time=1) and contains(sixth, Fraction(1, 6))
    half = quantity_of(ev("3 * 1 / 6 s"))
    assert half.dimension == Dimension(time=1) and contains(half, Fraction(1, 2))
    chained = quantity_of(ev("0.65 m / 65 / 143 m/s"))
    assert chained.dimension == Dimension(time=1) and contains(chained, Fraction(1, 14300))
    rate = quantity_of(ev("1 / (6 s)"))
    assert rate.dimension == Dimension(time=-1) and contains(rate, Fraction(1, 6))


def test_a_fraction_numeral_prints_as_it_was_written():
    source = 'scene "s"\n\ntier 1\n\nstep 1 / 6 s\n'
    assert "step 1 / 6 s" in printer.write_program(parser.parse(source), tables.load_constructs())


def _run(source: str):
    """The errors of the check, else the errors of the run, and the run (None where the check refused)."""
    from simulation.language import pipeline
    from simulation.language import run as language_run
    checked = pipeline.check(source, file="gap.scene")
    if checked.errors or checked.form is None:
        return list(checked.errors), None
    result = language_run.run(checked.form)
    return list(result.errors or ()), result


ACTION_HEAD = 'scene "s"\n\ntier 10\n\naxes 2\nstep 0.002 s\nplanet earth\ntheory newtonian\n\n'


def test_a_body_named_with_a_space_is_reached_by_a_line_of_an_action_world_rule_6_2_3b():
    source = ACTION_HEAD + ('coordinate along\n  start 0 m\n  rate 0 m/s\nbody "The ball"\n  mass 0.05 kg\n'
                            '  place = (along, -along * 0.1)\n\nwatch far: "The ball".x reaches 0.1 m\n\nstop at 1 s\n')
    found, result = _run(source)
    assert not found and result.ok, found


def test_a_prescribed_place_needs_no_mass_and_a_coordinate_place_does_rule_6_2_3a():
    free = ACTION_HEAD + ('body Ship\n  place = (3 m/s * t, 0 m)\nbody Stone\n  mass 0.2 kg\n  place (0 m, 10 m)\n'
                          '  velocity (3 m/s, 0 m/s)\n\nwatch deck: Stone.y reaches 0 m\n\nstop at 1.5 s\n')
    found, result = _run(free)
    assert not found and result.ok, found
    held = ACTION_HEAD + ('coordinate along\n  start 0 m\n  rate 0 m/s\nbody Ball\n  place = (along, -along * 0.1)\n\n'
                          'stop at 1 s\n')
    assert [e.code for e in _run(held)[0]] == ["E605"]


PENDULUM = ACTION_HEAD + ('anchor Pivot\n  place (0 m, 0 m)\ncoordinate theta\n  start 0.5 rad\n  rate 0 rad/s\n'
                          'body Bob\n  mass 1 kg\n  place = (sin(theta) * 1 m, -cos(theta) * 1 m)\n\n'
                          'watch low: Bob.x reaches 0 m\n'
                          'ask at_step = theta at 0.2 s\nask inside = theta at 0.201 s\nask rate = theta.v at 0.201 s\n'
                          'ask place = Bob at 0.201 s\nask across = Bob.x at (low.time * 2)\n\nstop at 1.5 s\n')


def _answers(source: str):
    from simulation.language import answers, pipeline
    from simulation.language import run as language_run
    checked = pipeline.check(source, file="gap.scene")
    assert not checked.errors, checked.errors
    result = language_run.run(checked.form)
    assert result.ok, result.errors
    found = answers.answer_questions(result, checked.form)
    return {question.label: answer for question, answer in zip(checked.form.questions, found)}


def test_an_action_world_is_read_at_a_moment_and_at_a_moment_read_from_the_run_rules_6_6_3a_and_6_6_3b():
    """A pendulum of 1 m let go at 0.5 rad: its angle, rate and place between two steps are Hermite's quintic, the
    place is (sin theta, -cos theta) of the angle read, and at twice the time of the lowest point the bob is at the
    other end of its swing, x = -sin(0.5) m within the run's error."""
    import math
    got = _answers(PENDULUM)
    assert all(a.error is None for a in got.values()), {k: a.error for k, a in got.items()}
    assert got["at_step"].value.lower == got["at_step"].value.upper  # a step's end: the state's own
    theta = got["inside"].value
    assert got["inside"].label == "estimated" and theta.dimension == got["at_step"].value.dimension
    assert got["rate"].value.value < 0.0
    x, y = got["place"].value.components
    assert abs(x.value - math.sin(theta.value)) < 1e-12 and abs(y.value + math.cos(theta.value)) < 1e-12
    assert abs(got["across"].value.value + math.sin(0.5)) < 1e-6


_FIRST = """scene "first"
tier 10
axes 2
step 0.01 s
planet earth
theory newtonian
coordinate th
  start 0.5 rad
  rate 0 rad/s
body Bob
  mass 1 kg
  place = (sin(th) * 1 m, -cos(th) * 1 m)
watch bottom: Bob.x reaches 0 m
stop at 3 s
"""


def _chained(tmp_path, second: str):
    from simulation.language import answers, pipeline
    from simulation.language import run as language_run
    (tmp_path / "FIRST.scene").write_text(_FIRST, encoding="utf-8")
    path = tmp_path / "SECOND.scene"
    path.write_text(second, encoding="utf-8")
    checked = pipeline.check(second, file=str(path), folder=tmp_path)
    if checked.form is None:
        return checked.errors, None
    ran = language_run.run(checked.form)
    return ran.errors, {a.name: a for a in answers.answer_questions(ran, checked.form)}


def test_a_chained_run_starts_from_the_other_worlds_state_at_its_moment_rule_6_4_6(tmp_path):
    """The pendulum handed on at its second pass through the bottom keeps the energy it had: the bob's speed there is
    the speed of a fall through 1 m (1 - cos 0.5) from rest, in the first world's pull, and the clock starts at 0."""
    second = _FIRST.replace('"first"', '"second"').replace("  start 0.5 rad\n  rate 0 rad/s\n", "")
    second = second.replace("watch bottom", "start from FIRST at bottom[2]\nwatch bottom")
    second = second.replace("stop at 3 s", "ask rate0 = th.v at 0 s\nask angle0 = th at 0 s\nask half = bottom.time\n"
                            "stop at 2 s")
    found, got = _chained(tmp_path, second)
    assert not found
    g = 9.82  # near the ground, to the share the comparison needs (rate to 1e-3)
    expected = (2 * g * (1 - __import__("math").cos(0.5))) ** 0.5
    assert abs(abs(got["rate0"].value.value) - expected) < 2e-3 * expected
    assert abs(got["angle0"].value.value) < 1e-3
    assert got["rate0"].label == "estimated"  # handed from an action world's interpolant (rule 6.6.3a)
    # the next pass through the bottom comes half a period later, 1.0187 s for 1 m at 0.5 rad (T0 (1 + θ²/16) / 2)
    assert abs(got["half"].value.value - 1.0187) < 2e-3


def test_a_chained_run_refuses_a_moment_past_the_stop_a_missing_file_and_a_cycle(tmp_path):
    late = _FIRST.replace('"first"', '"late"').replace("  start 0.5 rad\n  rate 0 rad/s\n", "")
    late = late.replace("watch bottom", "start from FIRST at 9 s\nwatch bottom")
    found, _ = _chained(tmp_path, late)
    assert [e.code for e in found] == ["E802"] and found[0].primary.line == late.split("\n").index("start from FIRST at 9 s") + 1
    missing = late.replace("FIRST at 9 s", "NOWHERE at 1 s")
    assert [e.code for e in _chained(tmp_path, missing)[0]] == ["E701"]
    loop = late.replace("FIRST at 9 s", "SECOND at 1 s")
    assert [e.code for e in _chained(tmp_path, loop)[0]] == ["E703"]


def test_an_error_after_the_hand_over_names_the_line_the_author_wrote(tmp_path):
    second = _FIRST.replace('"first"', '"second"').replace("  start 0.5 rad\n  rate 0 rad/s\n", "")
    second = second.replace("watch bottom", "start from FIRST at end\nwatch bottom")
    second = second.replace("stop at 3 s", "ask bad = Nope.x at 0 s\nstop at 1 s")
    found, _ = _chained(tmp_path, second)
    assert [e.code for e in found] == ["E305"]
    assert found[0].primary.line == second.split("\n").index("ask bad = Nope.x at 0 s") + 1


def test_a_rational_exponent_takes_the_power_of_a_dimension_that_holds_it_rule_5_3a():
    """`(4 m^2/s^2)^(3/2)` is 8 m^3/s^3; m^(1/2) is no dimension (E402); the exponent prints as written."""
    cube = quantity_of(ev("(4 m^2/s^2)^(3/2)"))
    assert cube.dimension == Dimension(length=3, time=-3) and contains(cube, Fraction(8))
    assert contains(quantity_of(ev("4^(-1/2)")), Fraction(1, 2))
    root = ev("(4 m)^(1/2)")
    assert [e.code for e in root.errors] == ["E402"]
    source = 'scene "s"\n\ntier 1\n\nlet a = 2^(247/243)\n'
    assert "let a = 2^(247/243)" in printer.write_program(parser.parse(source), tables.load_constructs())


def test_a_drag_of_the_cube_of_the_speed_starts_at_rest_rule_5_3a():
    """R = k |v|^3 / 3 written (v . v)^(3/2) runs from rest (its second slope at rest is zero), and the ball falls as
    v_T tanh(g t / v_T), v_T = sqrt(m g / k), with g the pull near the ground to 1e-4."""
    import math
    source = """scene "drag from rest"
tier 10
let k = 0.001 kg/m
axes 2
step 0.002 s
planet earth
theory newtonian
body Ball
  mass 0.1 kg
  place (0 m, 100 m)
  velocity (0 m/s, 0 m/s)
dissipation air = 1 / 3 * k * dot(Ball.v, Ball.v)^(3/2)
ask fall = Ball.v.y at 2 s
stop at 2 s
"""
    from simulation.language import answers, pipeline
    from simulation.language import run as language_run
    checked = pipeline.check(source, file="drag.scene")
    assert checked.form is not None, checked.errors
    ran = language_run.run(checked.form)
    assert ran.ok, ran.errors
    fall = answers.answer_questions(ran, checked.form)[0].value.value
    g = 9.8203  # the pull 100 m up, to the share the comparison needs
    terminal = math.sqrt(0.1 * g / 0.001)
    assert abs(-fall - terminal * math.tanh(g * 2 / terminal)) < 2e-3


def test_a_unit_symbol_used_as_a_name_is_refused_by_saying_so():
    """A body named A, a coordinate named s: E303 names the unit, where the grammar would say only E200."""
    source = ('scene "names"\ntier 10\naxes 2\nstep 0.01 s\nplanet earth\ntheory newtonian\ncoordinate s\n'
              '  start 0.5 rad\n  rate 0 rad/s\nbody A\n  mass 1 kg\n  place = (sin(s) * 1 m, -cos(s) * 1 m)\n'
              'stop at 1 s\n')
    found, _ = _run(source)
    refused = [(e.code, e.primary.line) for e in found if e.code == "E303"]
    assert (("E303", 7) in refused) and (("E303", 10) in refused)
    assert any("ampere" in e.message for e in found) and any("second" in e.message for e in found)


def test_a_let_named_as_a_unit_is_reported_and_not_hidden_by_a_failure_of_the_compiler():
    """`let day = 86400 s` used later: E303 on the let, not E901 from the names that depend on it."""
    source = ('scene "s"\ntier 10\nlet day = 86400 s\nlet week = 7 * day\naxes 2\nstep 1 s\ntheory newtonian\n'
              'body Ball\n  mass 1 kg\n  place (0 m, 0 m)\n  velocity (0 m/s, 0 m/s)\nstop at week\n')
    found, _ = _run(source)
    codes = {e.code for e in found}
    assert "E303" in codes and "E901" not in codes
