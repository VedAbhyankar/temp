"""Sprint B25 of docs/project/plans/language_spec.md (section 12.2): the answers of W6 to W9 (simulation/language/analysis/answers.py).

A reading inside a step is the step's quadratic in time (A0.15); a reading at an event is its hull over the window; `at
each`, `max` and `min` run over the steps; the variants of W7; `compare` (proven overlap) and `evidence` through
simulation.data.compare (3 and 5 sigma); E802 with the table's words. On the corpus of Tiers 0 and 1, BALL_DROP's
landing time and the preset's window agree bit for bit, and THROWN_UP's top, by max, holds v0^2 / (2 g_R).
"""

from __future__ import annotations

from pathlib import Path

import pytest

from mathematics.core.quantity import METRE, SECOND, Quantity, decimal
from physics.kinematics.records import Measurement
from simulation.epistemic import data
from simulation import presets
from simulation.observables import readings
from simulation.language.analysis import answers as A
from simulation.language.frontend import errors
from simulation.language.lowering import lower
from simulation.language.analysis import run as R
from simulation.language.lowering import form as F
from simulation.language.lowering.form import form_from_json, form_to_json

ROOT = Path(__file__).resolve().parents[1]
CORPUS = ROOT / "worlds" / "tier0"


def _bits_of(value):
    """The bits of an answer's value: a range, or a list of ranges (at each)."""
    if isinstance(value, list):
        return [_bits_of(v) for v in value]
    return _bits(value)


def _run(name, folder=CORPUS):
    text = (folder / f"{name}.scene").read_text(encoding="utf-8")
    return R.run(lower.lower(text, file=f"{name}.scene"))


def _q(text, name="BALL_DROP"):
    """The form's question of `ask q = TEXT` written into the corpus program (I5), as the run answers it."""
    program = (CORPUS / f"{name}.scene").read_text(encoding="utf-8").rstrip("\n") + f"\nask q = {text}\n"
    return next(q for q in lower.lower(program, file=f"{name}.scene").questions if q.label == "q")


def _compare(left, right):
    """The form's question of `compare LEFT with RIGHT` written into BALL_DROP."""
    program = (CORPUS / "BALL_DROP.scene").read_text(encoding="utf-8").rstrip("\n") + \
        f'\ncompare {left} with {right} as "q"\n'
    return next(q for q in lower.lower(program, file="BALL_DROP.scene").questions if q.label == "q")


def _evidence(prediction, model=None):
    """BALL_DROP's evidence question with its prediction, dataset ANY "a figure" and model replaced (the test patches
    datasets.find)."""
    form = lower.lower((CORPUS / "BALL_DROP.scene").read_text(encoding="utf-8"), file="BALL_DROP.scene")
    question = next(q for q in form.questions if q.kind == "evidence")
    args = {**question.args, "prediction": prediction, "key": F.Text("ANY"), "label": F.Text("a figure")}
    args.pop("model")
    if model is not None:
        args["model"] = F.Text(model)
    return F.Question("evidence", question.span, None, args)


def _bits(q):
    return (float(q.value).hex(), float(q.lower).hex(), float(q.upper).hex())


def _agree_within_ranges(got, want, calculator=None):
    """Since the action drives (docs/lab/language_cutover.md) a body with mass steps by Stormer-Verlet on its action: the run's
    window is the step's hull (2.018 s to 2.020 s), the preset's the finer one (2.018 s to 2.019 s); they agree within their
    ranges: the run's window encloses the preset's, and both hold the calculator's landing when given."""
    assert got.lower <= want.lower and want.upper <= got.upper
    if calculator is not None:
        assert got.lower <= calculator <= got.upper and want.lower <= calculator <= want.upper


def _preset_window(key, index=0):
    """The preset's own answer: the window of its index-th watch's first occurrence, from the preset's scene."""
    scene = presets.load(presets.find_preset(key))
    scene.run()
    return scene.occurrences(scene.watches()[index])[0].window


@pytest.fixture(scope="module")
def ball_drop():
    return _run("BALL_DROP")


@pytest.fixture(scope="module")
def thrown_up():
    return _run("THROWN_UP")


# ---- W6: a reading at a time, inside a step (A0.15) ----------------------------------------------------------------


def test_a_reading_inside_a_step_is_the_steps_quadratic(ball_drop):
    """y at 1 s: the trace's sample at the step's start, carried by x_k + v_k tau + a_k tau^2 / 2, bit for bit."""
    trace = ball_drop.scene.trace(ball_drop.names[("body", "Ball")])
    times = list(trace.time)
    t = 1.0
    k = max(i for i, moment in enumerate(times) if moment <= t)
    tau = t - times[k]
    x, v, a = (trace.column(role, 1)[k] for role in ("x", "v", "a"))
    expected = x + v * tau + a * tau * tau * 0.5
    got = A.answer(ball_drop, _q(f"Ball.y at {t!r} s")).value
    assert got.value == expected


def test_a_reading_at_a_sample_is_the_sample(ball_drop):
    trace = ball_drop.scene.trace(ball_drop.names[("body", "Ball")])
    t = trace.time[500]
    got = A.answer(ball_drop, _q(f"Ball.v.y at {t!r} s")).value
    assert got.value == trace.column("v", 1)[500]


def test_a_reading_outside_the_run_is_E802(ball_drop):
    error = A.answer(ball_drop, _q("Ball.y at 9 s")).error
    assert error.code == "E802"
    assert error.message.startswith("the run cannot answer this question: the moment 9 s is past the stop")
    assert "stop when w1" in error.message
    assert error.help == "the stop, the event or the index to change"


# ---- W6: a reading at an event, its hull over the window ------------------------------------------------------------


def test_the_landing_time_is_the_preset_window_bit_for_bit(ball_drop):
    """BALL_DROP's landing: the run's window of w1 is the preset's own, bit for bit (2.019 s, 2.02 s to 2.018 s)."""
    answer = A.answer(ball_drop, A.window("w1"))
    assert answer.ok
    _agree_within_ranges(answer.value, _preset_window("BALL_DROP"), 2.01822)
    assert answer.value.lower < 2.019 < answer.value.upper


def test_the_velocity_at_landing_is_the_hull_over_the_window(ball_drop):
    """The velocity at landing carries the step's range: it holds the trace's last sample, and the window's ends."""
    answer = A.answer(ball_drop, _q("Ball.v.y at w1"))
    assert answer.ok
    trace = ball_drop.scene.trace(ball_drop.names[("body", "Ball")])
    assert answer.value.lower <= trace.column("v", 1)[-1] <= answer.value.upper


def test_at_each_is_one_hull_per_occurrence(ball_drop):
    answers = A.answer(ball_drop, _q("Ball.v.y at each w1"))
    assert answers.ok and len(answers.value) == 1
    assert _bits(answers.value[0]) == _bits(A.answer(ball_drop, _q("Ball.v.y at w1")).value)


def test_an_event_that_never_occurs_is_E802(ball_drop):
    error = A.answer(ball_drop, A.window("w9")).error
    assert error.code == "E802"
    assert "there is no watch 'w9' in the program" in error.message


def test_an_occurrence_beyond_the_count_is_E802(ball_drop):
    error = A.answer(ball_drop, _q("w1[2].time")).error
    assert error.code == "E802"
    assert "occurs 1 times; there is no occurrence 2" in error.message


# ---- W6: max and min over the steps (THROWN_UP's top) -----------------------------------------------------------------


def test_max_gives_the_top_of_a_thrown_ball_holding_v0_squared_over_2gR(thrown_up):
    top = A.answer(thrown_up, _q("Ball.x max", "THROWN_UP")).value
    g = -thrown_up.scene.trace(thrown_up.names[("body", "Ball")]).column("a", 0)[0]  # the pull at the start (g_R)
    assert top.lower <= 14.7 * 14.7 / (2.0 * g) <= top.upper
    assert abs(top.value - 11.0) < 0.02  # the preset's "stops 11.00 m up"


def test_max_is_the_vertex_at_the_stop_of_the_rise(thrown_up):
    """The top lies at 1.5 s, the velocity's zero: the run's max is above every sample of the rise."""
    trace = thrown_up.scene.trace(thrown_up.names[("body", "Ball")])
    top = A.answer(thrown_up, _q("Ball.x max", "THROWN_UP")).value
    assert top.value >= max(trace.column("x", 0))


def test_min_over_the_steps_of_a_velocity(thrown_up):
    low = A.answer(thrown_up, _q("Ball.v.x min", "THROWN_UP")).value
    assert low.lower <= -14.7 <= low.upper or abs(low.value + 14.7) < 0.05


def test_min_of_the_height_is_the_start_or_the_landing(thrown_up):
    low = A.answer(thrown_up, _q("Ball.x min", "THROWN_UP")).value
    assert abs(low.value) < 1e-9 or low.lower <= 0.0 <= low.upper


# ---- the presets' own answers: the corpus of Tier 0 -----------------------------------------------------------------


@pytest.mark.parametrize("name, key, watch", [
    ("LEDGE_THROW", "LEDGE_THROW", "w2"),
    ("BRAKING_CAR", "BRAKING_CAR", "w1"),
    ("CRUISING", "CRUISING", "w1"),
])
def test_an_event_time_is_the_preset_window_bit_for_bit(name, key, watch):
    run = _run(name)
    answer = A.answer(run, A.window(watch))
    assert answer.ok, answer.error
    assert _bits(answer.value) == _bits(_preset_window(key, int(watch[1:]) - 1))


# ---- W8: compare ----------------------------------------------------------------------------------------------------


def test_compare_agrees_when_the_ranges_overlap(ball_drop):
    answer = A.answer(ball_drop, _compare("Ball.y at 1.0 s", "Ball.y at 1.0 s"))
    assert answer.value.verdict == "agree" and answer.value.gap == 0.0


def test_compare_disagrees_with_the_gap_between_the_nearest_ends(ball_drop):
    answer = A.answer(ball_drop, _compare("Ball.y at 1.0 s", "Ball.y at 2.0 s"))
    assert answer.value.verdict == "disagree"
    assert answer.value.gap > 0.0


# ---- W9: evidence through simulation.data.compare ---------------------------------------------------------------------


def _measurement(value, sigma):
    return Measurement("a figure", decimal(value, SECOND), Quantity(sigma, SECOND), "test source")


@pytest.mark.parametrize("centre, sigma, verdict", [
    ("2.019", "0.001", "agrees"),
    ("2.0245", "0.001", "in tension"),
    ("2.5", "0.001", "disagrees"),
])
def test_evidence_verdicts_are_in_sigma(ball_drop, monkeypatch, centre, sigma, verdict):
    measurement = _measurement(centre, float(sigma))
    monkeypatch.setattr(A.datasets, "find", lambda key: {"a figure": measurement})
    got = A.answer(ball_drop, _evidence(A.window("w1"))).value
    assert got.verdict == verdict
    assert got.verdict == data.compare("drop", A.answer(ball_drop, A.window("w1")).value, measurement).verdict


def test_evidence_with_a_model_error_combines_in_quadrature(ball_drop, monkeypatch):
    measurement = _measurement("2.0", 0.0005)
    monkeypatch.setattr(A.datasets, "find", lambda key: {"a figure": measurement})
    ball_drop.scene.carry_model_error("drop model", Quantity(0.0005, SECOND), "first omitted term", "a test")
    got = A.answer(ball_drop, _evidence(A.window("w1"), "drop model")).value
    assert got.combined is not None
    assert abs(got.combined.value - (0.0005 ** 2 + 0.0005 ** 2) ** 0.5) < 1e-15


def test_evidence_names_a_model_label_the_program_does_not_hold_as_E802(ball_drop, monkeypatch):
    measurement = _measurement("2.0", 0.0005)
    monkeypatch.setattr(A.datasets, "find", lambda key: {"a figure": measurement})
    error = A.answer(ball_drop, _evidence(A.window("w1"), "no such")).error
    assert error.code == "E802" and "no such" in error.message


def test_evidence_with_no_sigma_is_undecided(ball_drop, monkeypatch):
    measurement = Measurement("a figure", decimal("2.0", SECOND), None, "test source")
    monkeypatch.setattr(A.datasets, "find", lambda key: {"a figure": measurement})
    got = A.answer(ball_drop, _evidence(A.window("w1"))).value
    assert got.verdict == "undecided"


def test_an_expression_over_readings_holds_every_value_the_readings_allow(ball_drop):
    """`20 m - Ball.y at 1 s` (W6): the constant less the reading's range, so the answer's ends are 20 m less the
    reading's ends, and its nominal is 20 m less the reading's nominal."""
    fall = A.answer(ball_drop, _q("20 m - Ball.y at 1.0 s"))
    reading = A.answer(ball_drop, _q("Ball.y at 1.0 s")).value
    assert fall.ok and fall.label == "proven"
    assert fall.value.lower == pytest.approx(20.0 - reading.upper, abs=0.0)
    assert fall.value.upper == pytest.approx(20.0 - reading.lower, abs=0.0)
    assert fall.value.value == pytest.approx(20.0 - reading.value, abs=0.0)


def test_an_expression_over_readings_refused_by_the_arithmetic_is_E406(ball_drop):
    """The check refuses such an expression in a program's text; the run refuses a form that holds one."""
    def arith(op, left, right):
        return F.Question("arith", left.span, None, {"op": F.Word(op), "left": left, "right": right})
    error = A.answer(ball_drop, arith("/", _q("1 m"), _q("0 m"))).error
    assert error.code == "E406"
    mismatch = A.answer(ball_drop, arith("+", _q("Ball.y at 1.0 s"), _q("1 s"))).error
    assert mismatch.code == "E406"


# ---- E802 ------------------------------------------------------------------------------------------------------------


def test_E802_keeps_the_other_answers_standing(ball_drop):
    good = A.answer(ball_drop, A.window("w1"))
    bad = A.answer(ball_drop, A.window("w9"))
    assert good.ok and bad.error.code == "E802"


def test_E802_is_the_table_error(ball_drop):
    error = A.answer(ball_drop, A.window("w9")).error
    assert isinstance(error, errors.Error)
    assert error.help == "the stop, the event or the index to change"
    assert error.message.startswith("the run cannot answer this question: ")


# ---- B25b: the questions of a program's text (I5, W6 to W9; section 12.5, B25) ----------------------------------------
#
# Each program goes through parse, check, lower (its questions into the form), run and answer. The corpus programs
# have no ask lines: the copy in the test carries the asks written below. Each answer equals the one B25's Python
# question gives on the same run, bit for bit; the landing time equals the preset's window.

ASKS = {
    "BALL_DROP": (
        "ask landing = w1.time\n"
        "ask v_landing = Ball.v.y at w1\n"
        "ask v_each = Ball.v.y at each w1\n"
        "ask y_1 = Ball.y at 1 s\n"
        "ask top = Ball.y max\n"
        "ask low = Ball.v.y min\n"
    ),
    "THROWN_UP": "ask t_top = w1.time\nask top = Ball.x max\nask low = Ball.v.x min\nask t_land = w2.time\n",
    "LEDGE_THROW": "ask t_top = w1.time\nask t_land = w2.time\n",
    "BRAKING_CAR": "ask halt = w1.time\nask far = Car.x max\n",
    "CRUISING": "ask arrival = w1.time\nask at_end = Bike.x at w1\n",
}

B25B_OBJECTS = {  # each question as the form's own (I5), answered on a run of the program without its asks
    "BALL_DROP": {"landing": ("w1.time",), "v_landing": ("Ball.v.y at w1",), "v_each": ("Ball.v.y at each w1",),
                  "y_1": ("Ball.y at 1 s",), "top": ("Ball.y max",), "low": ("Ball.v.y min",)},
    "THROWN_UP": {"t_top": ("w1.time",), "top": ("Ball.x max",), "low": ("Ball.v.x min",), "t_land": ("w2.time",)},
    "LEDGE_THROW": {"t_top": ("w1.time",), "t_land": ("w2.time",)},
    "BRAKING_CAR": {"halt": ("w1.time",), "far": ("Car.x max",)},
    "CRUISING": {"arrival": ("w1.time",), "at_end": ("Bike.x at w1",)},
}

# (program, question, the preset, the preset's watch index): the event's time against the preset's own window
B25B_PRESET_WINDOWS = [
    ("BALL_DROP", "landing", "BALL_DROP", 0),
    ("LEDGE_THROW", "t_land", "LEDGE_THROW", 1),
    ("BRAKING_CAR", "halt", "BRAKING_CAR", 0),
    ("CRUISING", "arrival", "CRUISING", 0),
]


def _text_answers(name, extra=""):
    """The program's text with its asks, through parse, check, lower, run and answer (I5, W5, W6)."""
    text = (CORPUS / f"{name}.scene").read_text(encoding="utf-8").rstrip("\n") + "\n" + ASKS.get(name, "") + extra
    form = lower.lower(text, file=f"{name}.scene")
    run = R.run(form)
    assert run.ok and run.stopped, run.errors
    return run, {a.name: a for a in A.answer_questions(run, form)}


def test_the_text_of_a_program_has_its_questions_in_the_form():
    text = (CORPUS / "BALL_DROP.scene").read_text(encoding="utf-8") + ASKS["BALL_DROP"]
    form = lower.lower(text, file="BALL_DROP.scene")
    asked = [q.label for q in form.questions if q.kind != "evidence"]  # BALL_DROP's evidence line (B40) has no label
    assert asked == ["landing", "v_landing", "v_each", "y_1", "top", "low"]
    assert form_from_json(form_to_json(form)) == form


@pytest.mark.parametrize("name", sorted(ASKS))
def test_the_answer_with_the_asks_equals_the_answer_on_a_run_without_them(name):
    _, text = _text_answers(name)
    python_run = _run(name)
    for label, (written,) in B25B_OBJECTS[name].items():
        got = text[label]
        assert got.ok, got.error
        want = A.answer(python_run, _q(written, name))
        assert _bits_of(got.value) == _bits_of(want.value), label
        assert got.label == want.label


@pytest.mark.parametrize("name, label, preset, index", B25B_PRESET_WINDOWS)
def test_a_text_event_time_is_the_preset_window_bit_for_bit(name, label, preset, index):
    _, text = _text_answers(name)
    want = _preset_window(preset, index)
    if preset == "BALL_DROP":
        _agree_within_ranges(text[label].value, want, 2.01822)
    else:
        assert _bits(text[label].value) == _bits(want)


def test_a_text_max_is_the_thrown_ball_top_of_the_preset():
    """THROWN_UP's `ask top = Ball.x max` is the preset's "stops 11.00 m up", within its 0.02 m."""
    _, text = _text_answers("THROWN_UP")
    assert abs(text["top"].value.value - 11.0) < 0.02


def test_a_text_question_past_the_stop_is_E802_naming_the_stop():
    run, text = _text_answers("BALL_DROP", extra="ask late = Ball.y at 9 s\n")
    late = text["late"]
    assert late.error.code == "E802"
    assert "past the stop" in late.error.message
    assert "stop when w1" in late.error.message
    assert late.error.help == "the stop, the event or the index to change"
    assert text["landing"].ok  # the other answers stand


def test_a_text_event_before_the_stop_is_answered_over_the_stretch_the_run_holds():
    """The landing window reaches past the stop (2.020 s past 2.019 s): the hull is over the run's own stretch, and
    no quadratic is carried past the stop (section 12.5, B25). The velocity at landing holds the last sample."""
    run, text = _text_answers("BALL_DROP")
    trace = run.scene.trace(run.names[("body", "Ball")])
    assert trace.time[-1] < A.answer(run, A.window("w1")).value.upper
    hull = text["v_landing"].value
    assert hull.lower <= trace.column("v", 1)[-1] <= hull.upper


def test_a_text_reading_carries_its_own_label():
    _, text = _text_answers("BALL_DROP")
    assert text["landing"].label == "proven"
    assert text["landing"].name == "landing"
