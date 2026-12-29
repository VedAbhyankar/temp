"""The language gaps the book's worlds found (docs/book/OUTLINE.md, Chapter 5, 2026-12-26), each a rule of
docs/language/specification.md checked on its semantics."""

from __future__ import annotations

import math
from fractions import Fraction
from pathlib import Path

from mathematics.core.quantity import Dimension
from simulation.language.frontend import parser, printer, tables
from tests.test_language_evaluate import contains, ev, quantity_of

ROOT_DIR = Path(__file__).resolve().parents[1]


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
    from simulation.language.analysis import run as language_run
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
    from simulation.language.analysis import answers
    from simulation.language import pipeline
    from simulation.language.analysis import run as language_run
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


def test_a_large_negative_exponent_runs_and_its_range_is_zero_to_the_smallest_number_rule_5_7():
    """A softened floor, soft log(1 + exp(depth / soft)), half a metre above its surface: e^-4500 is no error."""
    from mathematics.special import functions
    from mathematics.core.quantity import Quantity
    tiny = functions.exp(Quantity(-5465.0))
    assert (tiny.lower, tiny.value, tiny.upper) == (0.0, 0.0, 5e-324)
    low = functions.exp(Quantity(-720.0))  # subnormal: stays positive with its own value
    assert 0.0 < low.lower <= low.value <= low.upper < 3e-312
    source = ACTION_HEAD + ('coordinate height\n  start 0.5 m\n  rate 0 m/s\nbody Ball\n  mass 0.1 kg\n'
                            '  place = (0 m, height)\n'
                            'potential floor = 1 / 2 * 20000 N/m * (0.0001 m * log(1 + exp((0.05 m - height) / 0.0001 m)))^2\n'
                            '\nstop at 0.4 s\n')
    found, result = _run(source)
    assert not found and result.ok, found


def test_a_power_of_a_positive_quantity_keeps_whole_units_rule_5_3():
    from mathematics.special import functions
    from mathematics.core.quantity import Dimension, DimensionError, Quantity
    cube = functions.rational_power(Quantity(4.0, Dimension(length=2)), 3, 2)
    assert cube.dimension == Dimension(length=3) and cube.lower <= 8.0 <= cube.upper
    third = quantity_of(ev("8 m^3 ^ (1/3)"))
    assert third.dimension == Dimension(length=1) and third.lower <= 2.0 <= third.upper and third.radius < 1e-14
    assert [e.code for e in _run(ACTION_HEAD + "let a = 2 m ^ 1.5\nstop at 1 s\n")[0]] == ["E406"]


def test_a_body_at_rest_under_a_cubic_drag_falls_as_the_closed_form_says_rule_6_3_9():
    """y(1 s) = 10 m - ln cosh(sqrt(g k)) / k, k = c / m = 0.1 /m: written as norm(v)^3 and as dot(v, v)^(3/2)."""
    for drag in ("norm(Ball.v)^3", "dot(Ball.v, Ball.v)^(3/2)"):
        source = ('scene "s"\n\ntier 10\n\naxes 2\nstep 0.002 s\ntheory newtonian\n\ncoordinate height\n  start 10 m\n'
                  '  rate 0 m/s\nbody Ball\n  mass 0.1 kg\n  place = (0 m, height)\n'
                  'potential weight = 0.1 kg * 9.80665 m/s^2 * height\n'
                  f'dissipation drag = 1 / 3 * 0.01 kg/m * {drag}\n\nstop at 1 s\n')
        found, result = _run(source)
        assert not found and result.ok, found
        (record,) = result.scene._lagrangian.records.values()
        y = record.history[-1][1].q[0]
        assert abs(float(getattr(y, "value", y)) - 5.735979) < 1e-5


def test_the_norm_of_a_vector_at_rest_has_slope_zero_and_a_range_holding_zero_has_every_unit_slope_rule_6_3_9():
    from mathematics.core import numbers
    from mathematics.core.quantity import Quantity
    tag = numbers.new_tag(False)
    still = numbers.Arrow(numbers.Jet(0.0, 1.0, tag), numbers.Jet(0.0, 0.0, tag))
    assert numbers.length(still) == 0.0
    tag = numbers.new_tag(True)
    vague = numbers.vector(numbers.seeded(Quantity(0.0, radius=1e-9), 3.0, tag),
                           numbers.seeded(Quantity(0.0, radius=1e-9), 4.0, tag))
    slope = numbers.length(vague).slope
    assert slope.lower <= -5.0 and slope.upper >= 5.0


def test_a_body_and_a_coordinate_may_take_a_units_symbol_as_their_name_rule_3_6():
    """Bodies A and B and a coordinate c: c(1 s) = F t^2 / (2 (m_A + m_B)) = 0.25 m under 0.1 N on two 0.1 kg."""
    source = ('scene "s"\n\ntier 10\n\naxes 2\nstep 0.002 s\ntheory newtonian\n\ncoordinate c\n  start 0 m\n'
              '  rate 0 m/s\nbody A\n  mass 0.1 kg\n  place = (c, 1 m)\nbody B\n  mass 0.1 kg\n'
              '  place = (c + 1 m, 0 m)\npotential V = 1 / 2 * 10 N/m * (distance(A, B) - 1 m)^2\n'
              'potential F = -0.1 N * c\n\nwatch far: A.x reaches 0.25 m\n\nstop at 1.1 s\n')
    found, result = _run(source)
    assert not found and result.ok, found
    assert [e.code for e in _run(source.replace("\nwatch far", "\nlet m = 2 kg\nwatch far"))[0]] == ["E303"]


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
    from simulation.language.analysis import answers
    from simulation.language import pipeline
    from simulation.language.analysis import run as language_run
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

def test_a_let_named_as_a_unit_is_reported_and_not_hidden_by_a_failure_of_the_compiler():
    """`let day = 86400 s` used later: E303 on the let, not E901 from the names that depend on it."""
    source = ('scene "s"\ntier 10\nlet day = 86400 s\nlet week = 7 * day\naxes 2\nstep 1 s\ntheory newtonian\n'
              'body Ball\n  mass 1 kg\n  place (0 m, 0 m)\n  velocity (0 m/s, 0 m/s)\nstop at week\n')
    found, _ = _run(source)
    codes = {e.code for e in found}
    assert "E303" in codes and "E901" not in codes


def test_a_chained_world_prints_and_reads_back_rule_6_4_6():
    from simulation.language import pipeline
    text = (ROOT_DIR / "worlds" / "book" / "GALILEO_116V_FLIGHT.scene").read_text(encoding="utf-8")
    once = pipeline.format_text(text)
    assert once is not None and "\nstart from GALILEO_116V_RAMP at leave\n" in once and pipeline.format_text(once) == once


def test_still_is_a_name_except_at_the_start_of_a_films_still_at_rule_3_6():
    source = ACTION_HEAD + ('coordinate still\n  start 0 m\n  rate 0 m/s\nbody Ball\n  mass 0.1 kg\n'
                            '  place = (still, 1 m)\npotential push = -0.1 N * still\n\nstop at 1 s\nask x = still at 1 s\n'
                            'film fps 30 size 640 x 360\nshot layout plane from 0 s to 1 s seconds 2\nstill at 0.5 s\n')
    from simulation.language import pipeline
    checked = pipeline.check(source, file="still.scene")
    assert not checked.errors and "\nstill at 0.5 s\n" in pipeline.format_text(source), checked.errors


def test_gravity_in_a_world_of_laws_pulls_and_a_construct_it_cannot_hold_is_refused_rule_6_3_8():
    """A uniform field was left out of a world of laws' run, silently: the body stayed at rest."""
    head = ('scene "s"\n\ntier 10\n\naxes 2\nstep 0.001 s\ngravity (0 m/s^2, -9.81 m/s^2)\nbody Bob\n  mass 1 kg\n'
            '  place (0 m, 0 m)\n  velocity (0 m/s, 0 m/s)\n')
    law = 'potential s = 1/2 * 0 N/m * dot(Bob, Bob)\n\nstop at 1 s\n'
    found, result = _run(head + law)
    assert not found and result.ok, found
    (record,) = result.scene._lagrangian.records.values()
    assert abs(float(record.history[-1][1].q[1]) + 4.905) < 1e-3
    found, _result = _run(head + "spring Bob to (0 m, 0 m)\n" + law)
    assert "E452" in [e.code for e in found]


def test_a_gravitational_mass_apart_from_the_inertial_mass_falls_faster_and_needs_the_bend_of_a5_48():
    """Twice the gravitational mass falls with twice g; in our universe the program is refused."""
    head = 'scene "s"\n\ntier 10\n\naxes 2\nstep 0.001 s\ngravity (0 m/s^2, -9.81 m/s^2)\n'
    body = ('body Bob\n  mass 1 kg\n  gravitational_mass 2 kg\n  place (0 m, 0 m)\n  velocity (0 m/s, 0 m/s)\n'
            '\nstop at 1 s\n')
    found, result = _run(head + "bend A5.48 on\n" + body)
    assert not found and result.ok, found
    (record,) = result.scene._lagrangian.records.values()
    assert abs(float(record.history[-1][1].q[1]) + 9.81) < 1e-3
    found, _result = _run(head + body)
    assert [e.code for e in found] == ["E453"]


def test_a_coordinates_rate_is_one_quantity_a_watch_reads_rule_6_6_3b():
    """`theta.v` was typed as a vector of the scene's axes (E401) and the watch had no body to run on (E801)."""
    source = ('scene "s"\n\ntier 10\n\naxes 2\nstep 0.002 s\nplanet earth\n\ncoordinate theta\n  start 0.3 rad\n'
              '  rate 0 rad/s\nbody Bob\n  mass 1 kg\n  place = (1 m * sin(theta), -1 m * cos(theta))\n\n'
              'watch turn: theta.v reaches 0 rad/s\nwatch low: theta reaches 0 rad\n\nstop at 1.5 s\n')
    found, result = _run(source)
    assert not found and result.ok, found
    g = 3.986004418e14 / 6371008.8 ** 2
    half = math.pi * math.sqrt(1.0 / g) * (1 + 0.3 ** 2 / 16 + 11 * 0.3 ** 4 / 3072)
    turn, low = (result.scene.occurrences(result.names[("watch", name)])[0].window for name in ("turn", "low"))
    assert abs(turn.value - half) < 1e-5 and abs(low.value - half / 2) < 1e-5
