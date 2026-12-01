"""Sprint B25 of docs/project/plans/language_spec.md (section 12.2): the answers of W6 to W9 (simulation/language_next/answers.py).

A reading inside a step is the step's quadratic in time (A0.15); a reading at an event is its hull over the window; `at
each`, `max` and `min` run over the steps; the variants of W7; `compare` (proven overlap) and `evidence` through
simulation.data.compare (3 and 5 sigma); E802 with the table's words. On the corpus of Tiers 0 and 1, BALL_DROP's
landing time and the preset's window agree bit for bit, and THROWN_UP's top, by max, holds v0^2 / (2 g_R).
"""

from __future__ import annotations

from pathlib import Path

import pytest

from mathematics.quantity import Quantity, SECOND, decimal
from physics.kinematics.records import Measurement
from simulation import data, presets, readings
from simulation.language_next import answers as A
from simulation.language_next import errors, lower
from simulation.language_next import run as R

ROOT = Path(__file__).resolve().parents[1]
CORPUS = ROOT / "tests" / "language" / "corpus" / "tier0"


def _run(name, folder=CORPUS):
    text = (folder / f"{name}.scene").read_text(encoding="utf-8")
    return R.run(lower.lower(text, file=f"{name}.scene"))


def _bits(q):
    return (float(q.value).hex(), float(q.lower).hex(), float(q.upper).hex())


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
    got = A.answer(ball_drop, A.At(A.Component("Ball", "x", 1), t)).value
    assert got.value == expected


def test_a_reading_at_a_sample_is_the_sample(ball_drop):
    trace = ball_drop.scene.trace(ball_drop.names[("body", "Ball")])
    t = trace.time[500]
    got = A.answer(ball_drop, A.At(A.Component("Ball", "v", 1), t)).value
    assert got.value == trace.column("v", 1)[500]


def test_a_reading_outside_the_run_is_E802(ball_drop):
    error = A.answer(ball_drop, A.At(A.Component("Ball", "x", 1), 9.0)).error
    assert error.code == "E802"
    assert error.message.startswith("the run cannot answer this question: the moment 9 s is outside the run")
    assert error.help == "the stop, the event or the index to change"


# ---- W6: a reading at an event, its hull over the window ------------------------------------------------------------


def test_the_landing_time_is_the_preset_window_bit_for_bit(ball_drop):
    """BALL_DROP's landing: the run's window of w1 is the preset's own, bit for bit (2.019 s, 2.02 s to 2.018 s)."""
    answer = A.answer(ball_drop, A.Window(A.Event("w1")))
    assert answer.ok
    assert _bits(answer.value) == _bits(_preset_window("BALL_DROP"))
    assert answer.value.lower < 2.019 < answer.value.upper


def test_the_velocity_at_landing_is_the_hull_over_the_window(ball_drop):
    """The velocity at landing carries the step's range: it holds the trace's last sample, and the window's ends."""
    answer = A.answer(ball_drop, A.At(A.Component("Ball", "v", 1), A.Event("w1")))
    assert answer.ok
    trace = ball_drop.scene.trace(ball_drop.names[("body", "Ball")])
    assert answer.value.lower <= trace.column("v", 1)[-1] <= answer.value.upper


def test_at_each_is_one_hull_per_occurrence(ball_drop):
    answers = A.answer(ball_drop, A.AtEach(A.Component("Ball", "v", 1), "w1"))
    assert answers.ok and len(answers.value) == 1
    assert _bits(answers.value[0]) == _bits(A.answer(ball_drop, A.At(A.Component("Ball", "v", 1), A.Event("w1"))).value)


def test_an_event_that_never_occurs_is_E802(ball_drop):
    error = A.answer(ball_drop, A.Window(A.Event("w9"))).error
    assert error.code == "E802"
    assert "there is no watch 'w9' in the program" in error.message


def test_an_occurrence_beyond_the_count_is_E802(ball_drop):
    error = A.answer(ball_drop, A.Window(A.Event("w1", k=2))).error
    assert error.code == "E802"
    assert "occurs 1 times; there is no occurrence 2" in error.message


# ---- W6: max and min over the steps (THROWN_UP's top) -----------------------------------------------------------------


def test_max_gives_the_top_of_a_thrown_ball_holding_v0_squared_over_2gR(thrown_up):
    top = A.answer(thrown_up, A.Extreme(A.Component("Ball", "x", 0), "max")).value
    g = -thrown_up.scene.trace(thrown_up.names[("body", "Ball")]).column("a", 0)[0]  # the pull at the start (g_R)
    assert top.lower <= 14.7 * 14.7 / (2.0 * g) <= top.upper
    assert abs(top.value - 11.0) < 0.02  # the preset's "stops 11.00 m up"


def test_max_is_the_vertex_at_the_stop_of_the_rise(thrown_up):
    """The top lies at 1.5 s, the velocity's zero: the run's max is above every sample of the rise."""
    trace = thrown_up.scene.trace(thrown_up.names[("body", "Ball")])
    top = A.answer(thrown_up, A.Extreme(A.Component("Ball", "x", 0), "max")).value
    assert top.value >= max(trace.column("x", 0))


def test_min_over_the_steps_of_a_velocity(thrown_up):
    low = A.answer(thrown_up, A.Extreme(A.Component("Ball", "v", 0), "min")).value
    assert low.lower <= -14.7 <= low.upper or abs(low.value + 14.7) < 0.05


def test_min_of_the_height_is_the_start_or_the_landing(thrown_up):
    low = A.answer(thrown_up, A.Extreme(A.Component("Ball", "x", 0), "min")).value
    assert abs(low.value) < 1e-9 or low.lower <= 0.0 <= low.upper


# ---- the presets' own answers: the corpus of Tier 0 -----------------------------------------------------------------


@pytest.mark.parametrize("name, key, watch", [
    ("LEDGE_THROW", "LEDGE_THROW", "w2"),
    ("BRAKING_CAR", "BRAKING_CAR", "w1"),
    ("CRUISING", "CRUISING", "w1"),
])
def test_an_event_time_is_the_preset_window_bit_for_bit(name, key, watch):
    run = _run(name)
    answer = A.answer(run, A.Window(A.Event(watch)))
    assert answer.ok, answer.error
    assert _bits(answer.value) == _bits(_preset_window(key, int(watch[1:]) - 1))


# ---- W7: the variants -----------------------------------------------------------------------------------------------


def test_a_variant_answers_on_its_own_run_and_is_labelled(ball_drop):
    text = (CORPUS / "BALL_DROP.scene").read_text(encoding="utf-8")

    def make_run(switch, on):
        step = "0.0005 s" if on else "0.001 s"
        return R.run(lower.lower(text.replace("step 0.001 s", f"step {step}"), file="BALL_DROP.scene"))

    fine = A.variant(make_run, A.Variant(A.Window(A.Event("w1")), "step", True))
    coarse = A.variant(make_run, A.Variant(A.Window(A.Event("w1")), "step", False))
    assert fine.variant == "step on" and coarse.variant == "step off"
    assert fine.run is not coarse.run
    assert fine.value.lower < 2.019 < fine.value.upper


# ---- W8: compare ----------------------------------------------------------------------------------------------------


def test_compare_agrees_when_the_ranges_overlap(ball_drop):
    same = A.Component("Ball", "x", 1)
    answer = A.answer(ball_drop, A.Compare(A.At(same, 1.0), A.At(same, 1.0)))
    assert answer.value.verdict == "agree" and answer.value.gap == 0.0


def test_compare_disagrees_with_the_gap_between_the_nearest_ends(ball_drop):
    y = A.Component("Ball", "x", 1)
    answer = A.answer(ball_drop, A.Compare(A.At(y, 1.0), A.At(y, 2.0)))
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
    got = A.answer(ball_drop, A.Evidence("drop", A.Window(A.Event("w1")), "ANY", "a figure")).value
    assert got.verdict == verdict
    assert got.verdict == data.compare("drop", A.answer(ball_drop, A.Window(A.Event("w1"))).value, measurement).verdict


def test_evidence_with_a_model_error_combines_in_quadrature(ball_drop, monkeypatch):
    measurement = _measurement("2.0", 0.0005)
    monkeypatch.setattr(A.datasets, "find", lambda key: {"a figure": measurement})
    model = data.ModelError(Quantity(0.0005, SECOND), "first omitted term", "a test")
    got = A.answer(ball_drop, A.Evidence("drop", A.Window(A.Event("w1")), "ANY", "a figure", model)).value
    assert got.combined is not None
    assert abs(got.combined.value - (0.0005 ** 2 + 0.0005 ** 2) ** 0.5) < 1e-15


# ---- E802 ------------------------------------------------------------------------------------------------------------


def test_E802_keeps_the_other_answers_standing(ball_drop):
    good = A.answer(ball_drop, A.Window(A.Event("w1")))
    bad = A.answer(ball_drop, A.Window(A.Event("w9")))
    assert good.ok and bad.error.code == "E802"


def test_E802_is_the_table_error(ball_drop):
    error = A.answer(ball_drop, A.Window(A.Event("w9"))).error
    assert isinstance(error, errors.Error)
    assert error.help == "the stop, the event or the index to change"
    assert error.message.startswith("the run cannot answer this question: ")
