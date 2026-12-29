"""The simulation layer at Tier 0: a scene of bodies on one line, one clock.

A ball dropped from 20 m in a scene lands where the calculator says: the scene
notices the landing at the end of the step that crosses the ground, proves a
window around it (from the last moment the ball was surely above the ground to
the first it was surely below), and finds the calculator's moment inside it.
That is a validated event. Every step, the scene also checks every body against
the calculator, and stops with ValidationError if any body's range misses.

Several bodies share the one clock. A police car starting from rest at 3 m/s^2
catches a speeder passing it at 30 m/s after 20 s, 600 m on, going 60 m/s. A
ball thrown up at 14.7 m/s turns at 1.5 s, 11.025 m up, and is back in the hand
at 3 s, falling at 14.7 m/s. A car braking from 30 m/s at 6 m/s^2 stops after
5 s and 75 m. A rocket burning at 20 m/s^2 for 10 s, then coasting at
-9.8 m/s^2, rises to 3040.8 m at 30.41 s and is back on the ground at 55.3195 s.

A scene starts at t = 0 and Reset returns it there. An edit at the start sets
the start; an edit later changes the motion from that moment, and Reset
discards it. A scheduled change of acceleration takes effect at the first step
whose time reaches its moment. Nothing stops a body at the ground or at another
body: at Tier 0, x = 0 is a place that stops no body.
"""

import pytest

from physics.kinematics import line_particle as particle_module
from mathematics.core.quantity import (
    METRE,
    METRE_PER_SECOND,
    METRE_PER_SECOND_SQUARED,
    SECOND,
    DimensionError,
    agrees,
    decimal,
    nominally_below,
    quoted,
)
from mathematics.geometry.vector import Vector2
from mathematics.core.units_dynamics import KILOGRAM
from registry_checks import missing_tests, numbered, uncited_enforcers
from simulation.observables import readings
from simulation.epistemic.assumptions import ASSUMPTIONS
from simulation.scene import DEFAULT_COLOR_PALETTE, Scene, ValidationError

MS, MS2 = METRE_PER_SECOND, METRE_PER_SECOND_SQUARED
G = decimal("-9.8", MS2)


def dropped_ball(step="0.001"):
    scene = Scene(step_size=decimal(step, SECOND))
    ball = scene.add_object("Ball", x=decimal("20", METRE), v=0.0 * MS, a=G)
    landing = scene.watch_position(ball.id, 0.0 * METRE)
    scene.stop_when(landing)
    return scene, ball, landing


def test_a_ball_dropped_in_a_scene_lands_where_the_calculator_says():
    scene, ball, landing = dropped_ball()

    assert scene.run()
    [event] = scene.occurrences(landing)
    assert event.validated
    assert agrees(event.window, event.calculator)
    assert agrees(event.window, quoted("2.02", SECOND))
    assert agrees(event.calculator, quoted("2.0203", SECOND))
    x_window, v_window = event.state_windows[ball.id]
    assert agrees(v_window, quoted("-19.8", MS))
    assert event.window.radius <= 0.0015
    assert event.noticed > event.calculator  # noticed at a step's end, after the fact
    assert agrees(scene.time, event.noticed)  # the scene stopped there


def test_two_bodies_in_one_scene_share_one_clock():
    scene = Scene(step_size=decimal("0.01", SECOND))
    first = scene.add_object("First", x=0.0 * METRE, v=1.0 * MS, a=0.0 * MS2)
    second = scene.add_object("Second", x=5.0 * METRE, v=-2.0 * MS, a=G)
    for _ in range(250):
        scene.step()

    assert agrees(scene.time, decimal("2.5", SECOND))
    first_times, second_times = scene.trace(first.id).time, scene.trace(second.id).time
    assert len(first_times) == len(second_times) == 251
    assert list(first_times) == list(second_times)


def test_a_police_car_catches_a_speeder_passing_at_30m_per_s_after_20s_600m_on():
    scene = Scene(step_size=decimal("0.01", SECOND))
    police = scene.add_object("Police car", x=0.0 * METRE, v=0.0 * MS, a=decimal("3", MS2))
    speeder = scene.add_object("Speeder", x=0.0 * METRE, v=decimal("30", MS), a=0.0 * MS2)
    caught = scene.watch_meeting(police.id, speeder.id)
    scene.stop_when(caught)

    assert scene.run()
    [event] = scene.occurrences(caught)  # passing at t = 0 is no meeting: they start together
    assert event.validated
    assert agrees(event.calculator, 20.0 * SECOND)
    police_x, police_v = event.state_windows[police.id]
    assert agrees(police_x, 600.0 * METRE) and agrees(police_v, 60.0 * MS)


def test_two_trains_that_start_together_and_part_never_meet_so_the_run_does_not_wait_for_them():
    scene = Scene(step_size=decimal("0.01", SECOND))
    eastbound = scene.add_object("Eastbound train", x=0.0 * METRE, v=decimal("20", MS), a=0.0 * MS2)
    westbound = scene.add_object("Westbound train", x=0.0 * METRE, v=decimal("-10", MS), a=0.0 * MS2)
    meet = scene.watch_meeting(eastbound.id, westbound.id)
    scene.stop_when(meet)

    assert not scene.run(limit=decimal("2", SECOND))  # A0.33: no moment after t = 0 reaches the stop
    assert agrees(scene.time, 0.0 * SECOND)  # the run takes no step: it is not waited for
    assert scene.occurrences(meet) == []  # passing at t = 0 is no meeting (see the test above)


def test_a_ball_thrown_up_at_14_7m_per_s_turns_at_1_5s_and_is_back_at_3s():
    scene = Scene(step_size=decimal("0.001", SECOND))
    ball = scene.add_object("Ball", x=0.0 * METRE, v=decimal("14.7", MS), a=G)
    top = scene.watch_velocity(ball.id, 0.0 * MS)
    back = scene.watch_position(ball.id, 0.0 * METRE)
    scene.stop_when(back)

    assert scene.run()
    [turn] = scene.occurrences(top)
    [catch] = scene.occurrences(back)  # leaving the hand at t = 0 is no arrival
    assert turn.validated and catch.validated
    assert agrees(turn.calculator, 1.5 * SECOND)
    assert agrees(turn.state_windows[ball.id][0], decimal("11.025", METRE))
    assert agrees(catch.calculator, 3.0 * SECOND)
    assert agrees(catch.state_windows[ball.id][1], decimal("-14.7", MS))


def test_a_car_braking_from_30m_per_s_at_6m_per_s2_stops_after_5s_and_75m():
    scene = Scene(step_size=decimal("0.001", SECOND))
    car = scene.add_object("Car", x=0.0 * METRE, v=decimal("30", MS), a=decimal("-6", MS2))
    stopped = scene.watch_velocity(car.id, 0.0 * MS)
    scene.stop_when(stopped)

    assert scene.run()
    [event] = scene.occurrences(stopped)
    assert event.validated
    assert agrees(event.calculator, 5.0 * SECOND)
    assert agrees(event.state_windows[car.id][0], 75.0 * METRE)


def test_a_rocket_burns_for_10s_then_coasts_up_to_3040_8m_and_back_down_at_55_3195s():
    scene = Scene(step_size=decimal("0.01", SECOND))
    rocket = scene.add_object("Rocket", x=0.0 * METRE, v=0.0 * MS, a=0.0 * MS2)
    scene.schedule_acceleration(
        rocket.id, 0.0 * SECOND, decimal("20", MS2), until=decimal("10", SECOND)
    )
    scene.schedule_acceleration(rocket.id, decimal("10", SECOND), G)  # the engine's cut-out, then G
    apex = scene.watch_velocity(rocket.id, 0.0 * MS)
    crash = scene.watch_position(rocket.id, 0.0 * METRE)
    scene.stop_when(crash)

    assert scene.run()
    [top], [down] = scene.occurrences(apex), scene.occurrences(crash)
    assert top.validated and down.validated
    assert agrees(top.calculator, quoted("30.408", SECOND))
    assert agrees(top.state_windows[rocket.id][0], quoted("3040.8", METRE))
    assert agrees(down.calculator, quoted("55.3195", SECOND))
    assert agrees(down.state_windows[rocket.id][1], quoted("-244.13", MS))


def test_a_scheduled_change_takes_effect_at_the_first_step_whose_time_reaches_it():
    scene = Scene(step_size=decimal("0.001", SECOND))
    cart = scene.add_object("Cart", x=0.0 * METRE, v=0.0 * MS, a=1.0 * MS2)
    scene.schedule_acceleration(cart.id, decimal("0.0105", SECOND), 1.0 * MS2)  # adds 1 to 1
    for _ in range(10):
        scene.step()
    assert agrees(scene.reading(cart.id).a, 1.0 * MS2)  # t = 0.010 s: not yet
    scene.step()
    assert agrees(scene.reading(cart.id).a, 2.0 * MS2)  # t = 0.011 s: the first step past 0.0105 s
    with pytest.raises(ValueError):
        scene.schedule_acceleration(cart.id, decimal("0.005", SECOND), 3.0 * MS2)  # already past


def test_reset_returns_the_scene_to_its_start():
    scene, ball, landing = dropped_ball()
    scene.run()
    scene.reset()

    assert agrees(scene.time, 0.0 * SECOND)
    assert agrees(scene.reading(ball.id).x, 20.0 * METRE)
    assert agrees(scene.reading(ball.id).v, 0.0 * MS)
    assert scene.occurrences(landing) == []
    assert len(scene.trace(ball.id).time) == 1
    assert scene.run() and scene.occurrences(landing)[0].validated  # and runs the same again


def test_an_edit_at_the_start_sets_the_start_and_a_later_edit_lasts_until_reset():
    scene, ball, _ = dropped_ball()
    scene.set_position(ball.id, 30.0 * METRE)
    scene.reset()
    assert agrees(scene.reading(ball.id).x, 30.0 * METRE)  # the start moved

    for _ in range(100):
        scene.step()
    scene.set_velocity(ball.id, 5.0 * MS)  # a throw upward, mid-fall
    for _ in range(100):
        scene.step()  # every step still validated against the calculator, which followed the edit
    reading = scene.reading(ball.id)
    assert agrees(reading.calculator_v, reading.v)
    assert agrees(reading.calculator_v, 5.0 * MS + G * decimal("0.1", SECOND))
    scene.reset()
    assert agrees(scene.reading(ball.id).v, 0.0 * MS)  # Reset discards the later edit


def test_every_step_checks_every_body_against_the_calculator(monkeypatch):
    # Break the integrator's honesty: step without declaring Euler's error. The
    # calculator's motion leaves the claimed range at once, and the scene stops.
    def overconfident_step(self, dt):
        self._x = self._x + self._v * dt
        self._v = self._v + self._a * dt

    scene, _, _ = dropped_ball(step="0.01")
    monkeypatch.setattr(particle_module.Particle1D, "step", overconfident_step)
    with pytest.raises(ValidationError):
        scene.step()


def test_bodies_pass_through_the_ground_and_through_each_other():
    scene = Scene(step_size=decimal("0.01", SECOND))
    ball = scene.add_object("Ball", x=decimal("20", METRE), v=0.0 * MS, a=G)
    riser = scene.add_object("Riser", x=0.0 * METRE, v=decimal("20", MS), a=G)
    for _ in range(400):
        scene.step()
    assert scene.reading(ball.id).x < -10.0 * METRE  # x = 0 is a place that stops no body
    # The riser started 20 m below the ball; they met at t = 1 s and passed through each other.
    assert scene.reading(riser.id).x > scene.reading(ball.id).x


def test_the_scene_refuses_wrong_dimensions_and_a_step_that_is_not_forward():
    scene = Scene(step_size=decimal("0.01", SECOND))
    with pytest.raises(DimensionError):
        scene.add_object("Ball", x=20.0 * SECOND, v=0.0 * MS, a=G)
    ball = scene.add_object("Ball", x=20.0 * METRE, v=0.0 * MS, a=G)
    with pytest.raises(DimensionError):
        scene.set_velocity(ball.id, 3.0 * MS2)
    with pytest.raises(DimensionError):
        scene.set_step_size(0.01 * METRE)
    with pytest.raises(ValueError):
        scene.set_step_size(0.0 * SECOND)
    with pytest.raises(DimensionError):
        scene.watch_position(ball.id, 0.0 * SECOND)


def test_a_watch_never_answered_runs_to_the_limit_and_says_so():
    scene = Scene(step_size=decimal("0.01", SECOND))
    ball = scene.add_object("Ball", x=0.0 * METRE, v=5.0 * MS, a=G)
    shelf = scene.watch_position(ball.id, 2.0 * METRE)  # it rises 1.276 m
    scene.stop_when(shelf)

    assert not scene.run(limit=decimal("10", SECOND))
    assert scene.occurrences(shelf) == []
    assert not nominally_below(scene.time, 10.0 * SECOND)  # A0.27: the limit is reached by the nominal clock


def test_a_stop_at_or_before_now_is_never_reached_and_run_takes_no_step():
    scene = Scene(step_size=decimal("0.01", SECOND))
    scene.add_object("Ball", x=0.0 * METRE, v=5.0 * MS, a=G)
    scene.stop_at_time(0.0 * SECOND)  # A0.33: at t = 0, no step crosses it

    assert not scene.run()
    assert scene.time.value == 0.0


def test_removing_a_body_removes_what_depends_on_it():
    scene, ball, landing = dropped_ball()
    other = scene.add_object("Other", x=0.0 * METRE, v=0.0 * MS, a=0.0 * MS2)
    meeting = scene.watch_meeting(ball.id, other.id)
    scene.schedule_acceleration(ball.id, decimal("1", SECOND), 0.0 * MS2)
    scene.remove_object(ball.id)

    assert [o.id for o in scene.objects()] == [other.id]
    assert landing not in scene.watches() and meeting not in scene.watches()
    assert scene.scheduled_changes() == []
    assert scene.stop is None


def test_the_scene_records_every_step():
    scene, ball, _ = dropped_ball(step="0.01")
    for _ in range(50):
        scene.step()
    trace = scene.trace(ball.id)

    assert len(trace.time) == len(trace.x) == len(trace.v) == len(trace.a) == 51
    assert all(later > earlier for earlier, later in zip(trace.time, trace.time[1:]))
    reading = scene.reading(ball.id)
    assert (trace.x[-1], trace.x_radius[-1]) == (reading.x.value, reading.x.radius)


def test_a_copy_of_a_scene_runs_on_its_own():
    scene, ball, _ = dropped_ball(step="0.01")
    for _ in range(10):
        scene.step()
    copy = scene.copy()
    for _ in range(10):
        copy.step()

    assert agrees(scene.time, decimal("0.1", SECOND)) and agrees(copy.time, decimal("0.2", SECOND))
    assert scene.reading(ball.id).x > copy.reading(ball.id).x


def test_names_and_colours_change_nothing_physical():
    plain, plain_ball, _ = dropped_ball(step="0.01")
    renamed, renamed_ball, _ = dropped_ball(step="0.01")
    renamed.set_name(renamed_ball.id, "Cannonball")
    renamed.set_color(renamed_ball.id, "#123456")
    for _ in range(100):
        plain.step()
        renamed.step()

    a, b = plain.reading(plain_ball.id), renamed.reading(renamed_ball.id)
    assert (a.x.value, a.x.radius, a.v.value) == (b.x.value, b.x.radius, b.v.value)
    assert plain_ball.color == DEFAULT_COLOR_PALETTE[0] and renamed_ball.color == "#123456"


def test_every_simulation_assumption_names_code_that_cites_it_and_a_test_that_exists():
    ids = [assumption.id for assumption in ASSUMPTIONS]
    assert len(ids) == len(set(ids)) and numbered(ids, 0)
    assert uncited_enforcers(ASSUMPTIONS) == []
    assert missing_tests(ASSUMPTIONS) == []


def test_a_body_moves_the_same_alone_or_in_company():
    alone, alone_ball, _ = dropped_ball(step="0.01")
    crowded, crowded_ball, _ = dropped_ball(step="0.01")
    for k in range(4):
        crowded.add_object(f"Other {k}", x=k * METRE, v=-k * MS, a=k * MS2)
    for _ in range(150):
        alone.step()
        crowded.step()

    a, b = alone.reading(alone_ball.id), crowded.reading(crowded_ball.id)
    assert (a.x.value, a.x.radius, a.v.value, a.v.radius) == (
        b.x.value,
        b.x.radius,
        b.v.value,
        b.v.radius,
    )


def test_moving_a_body_by_hand_across_a_watched_place_is_no_crossing():
    scene, ball, landing = dropped_ball(step="0.01")
    for _ in range(10):
        scene.step()
    scene.set_position(ball.id, -5.0 * METRE)  # carried below the ground by hand
    for _ in range(10):
        scene.step()
    assert scene.occurrences(landing) == []
    scene.set_position(ball.id, 5.0 * METRE)  # and back above it
    assert scene.run()  # the fall from 5 m is a landing
    [event] = scene.occurrences(landing)
    assert event.validated and event.window.lower > 0.2


def _refuses_two_lines_deep():
    from mathematics.core.enforcement import enforce

    enforce("A0.17", False, "a step must go forward")


def _undecided_two_lines_deep():
    from mathematics.core.enforcement import UNDECIDED, enforce

    enforce("A5.30", UNDECIDED, "the ground may turn")


def test_a_refusal_raised_by_enforce_is_read_as_the_id_it_carries():
    """C4: enforce puts the id on the exception, so the line scan (which would find
    enforcement.py's own raise line) is not needed."""
    with pytest.raises(ValueError) as refused:
        _refuses_two_lines_deep()
    assert readings.assumptions_behind(refused.value) == ["A0.17"]
    with pytest.raises(ArithmeticError) as undecided:
        _undecided_two_lines_deep()
    assert readings.assumptions_behind(undecided.value) == ["A5.30", "A0.11"]
    # a refusal wrapped in another keeps the inner id: the chain is read for the attribute too
    try:
        try:
            _refuses_two_lines_deep()
        except ValueError as inner:
            raise RuntimeError("a step failed") from inner
    except RuntimeError as outer:
        assert readings.assumptions_behind(outer) == ["A0.17"]


def test_a_refusal_names_the_assumption_whose_enforcer_refused_it():
    scene = Scene()
    with pytest.raises(ValueError) as refused:
        scene.set_step_size(decimal("-0.1", SECOND))  # a step must be surely positive
    assert "A0.35" in readings.assumptions_behind(refused.value)
    scene = Scene(axes=2)
    scene.add_body("Ball", Vector2(decimal("0", METRE), decimal("0", METRE)),
                   Vector2(decimal("1", METRE_PER_SECOND), decimal("0", METRE_PER_SECOND)),
                   decimal("1", KILOGRAM))  # fmt: skip
    scene.step()
    with pytest.raises(ValueError) as refused:
        scene.set_metric("manhattan")  # the metric is chosen before a run
    assert readings.assumptions_behind(refused.value) == ["A5.14"]
    with pytest.raises(TypeError) as refused:  # a place in seconds, refused by Tier 2's particle
        scene.add_body("Clock", decimal("1", SECOND), None, decimal("1", KILOGRAM))
    assert readings.assumptions_behind(refused.value) == ["A1.2"]
    assert readings.assumptions_behind(ValueError("made by hand")) == []
