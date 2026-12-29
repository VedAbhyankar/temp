"""The simulation at Tier 6: rigid bodies that turn, by torques, checked.

A wheel of 4 kg and radius 0.5 m, I = 0.5 kg m^2, driven by a 5 N m motor for 2 s
turns at 20 rad/s, through 20 rad: under forward Euler its angle carries the
declared 0.1 rad it may lag by; under velocity Verlet it is exact. Every step is
checked against the turning's own calculator, and a reset brings back the start.
"""

import math

import pytest

from mathematics.core.quantity import METRE, METRE_PER_SECOND, SECOND, decimal
from mathematics.geometry.vector import Vector2
from mathematics.core.units_dynamics import KILOGRAM
from physics.rotation import shapes
from mathematics.core.units_dynamics import NEWTON
from mathematics.core.units_rotation import NEWTON_METRE
from registry_checks import missing_tests, uncited_enforcers
from simulation.mechanics import frames as chosen_frames
from simulation.observables import readings
from simulation.epistemic.assumptions import TIER6_ASSUMPTIONS
from simulation.scene import Scene, ValidationError


def wheel_scene(method=None):
    scene = Scene(step_size=decimal("0.01", SECOND), axes=2)
    if method:
        scene.set_integrator(method)
    zero = Vector2(0.0 * METRE, 0.0 * METRE)
    wheel = scene.add_rigid_body("Wheel", zero, Vector2(0.0 * METRE_PER_SECOND, 0.0 * METRE_PER_SECOND),
                                 decimal("4", KILOGRAM), shapes.Disc(decimal("0.5", METRE)))  # fmt: skip
    scene.set_torque(wheel.id, "motor", decimal("5", NEWTON_METRE))
    scene.stop_at_time(decimal("2", SECOND))
    return scene, wheel


def test_a_wheel_turned_by_a_motor_is_checked_every_step_and_reset_to_its_start():
    scene, wheel = wheel_scene()
    assert scene.run()  # every step checked against the turning calculator
    now = scene.turning_of(wheel.id)
    assert abs(now["omega"].value - 20.0) < 1e-9 and abs(now["orientation"].value - 19.9) < 1e-9
    assert abs(now["orientation"].radius - 0.1) < 1e-9  # 1/2 alpha t dt, declared
    scene.reset()
    assert scene.turning_of(wheel.id)["omega"].value == 0.0
    assert list(scene.torques(wheel.id)) == ["motor"]


def test_under_velocity_verlet_the_turning_is_exact_under_a_constant_torque():
    scene, wheel = wheel_scene("velocity verlet")
    assert scene.run()
    angle = scene.turning_of(wheel.id)["orientation"]
    assert abs(angle.value - 20.0) < 1e-9 and angle.radius < 1e-9


def test_a_snapshot_reads_a_rigid_bodys_turning():
    scene, wheel = wheel_scene()
    scene.run()
    body = readings.snapshot(scene)["objects"][0]
    turning = body["turning"]
    assert turning["shape"] == "a disc of radius 0.5 m"
    assert turning["inertia"]["value"] == 0.5 and turning["agrees"] is True
    assert abs(turning["angular_momentum"]["value"] - 10.0) < 1e-9


def test_every_tier_6_simulation_assumption_names_code_that_cites_it_and_a_test_that_exists():
    assert [a.id for a in TIER6_ASSUMPTIONS] == ["A6.9", "A6.10", "A6.11", "A6.12", "A6.13", "A6.21"]
    assert uncited_enforcers(TIER6_ASSUMPTIONS) == []
    assert missing_tests(TIER6_ASSUMPTIONS) == []


def merry_go_round(torque=None):
    """A 200 kg disc of radius 2 m at 1 rad/s, a 0.5 kg ball sliding across it at 2 m/s."""
    scene = Scene(step_size=decimal("0.01", SECOND), axes=2)
    ride = scene.add_rigid_body(
        "Merry-go-round",
        x=Vector2(0.0 * METRE, 0.0 * METRE),
        v=Vector2(0.0 * METRE_PER_SECOND, 0.0 * METRE_PER_SECOND),
        mass=decimal("200", KILOGRAM),
        shape=shapes.Disc(decimal("2", METRE)),
        omega=decimal("1", METRE_PER_SECOND / METRE),
    )
    ball = scene.add_body(
        "Ball",
        x=Vector2(decimal("-2", METRE), 0.0 * METRE),
        v=Vector2(decimal("2", METRE_PER_SECOND), 0.0 * METRE_PER_SECOND),
        mass=decimal("0.5", KILOGRAM),
    )
    if torque is not None:
        scene.set_torque(ride.id, "motor", decimal(torque, NEWTON_METRE))
    return scene, ride, ball


def test_read_from_a_merry_go_round_a_free_ball_curves_until_its_four_forces_are_counted():
    scene, ride, ball = merry_go_round(torque="400")  # 400 N m on 400 kg m^2: 1 rad/s^2
    scene.set_frame(ride.id, turning=True)
    scene.stop_at_time(decimal("1", SECOND))
    assert scene.run()  # the verdict checked every step, the Euler force included
    _, row = scene.frame_view()
    assert row["holds"] and set(row["fictitious"]) == {"frame", "centrifugal", "Coriolis", "Euler"}
    # at 1 s the ball is at the centre, x' = 0: only the Coriolis force, -2 m w k x v'
    omega = 1.0 + 1.0 * 0.99  # the spin after 99 steps of 1 rad/s^2, w at the step's start
    speed = (row["v"][0].value ** 2 + row["v"][1].value ** 2) ** 0.5
    pull = (row["a"][0].value ** 2 + row["a"][1].value ** 2) ** 0.5
    assert pull == pytest.approx(2.0 * (omega + 0.01) * speed, rel=1e-9)
    scene.set_fictitious_forces(False)  # uncounted: a body pushed by no force accelerates
    assert not scene.frame_view()[1]["holds"]
    with pytest.raises(ValueError, match="A6.13"):
        scene.set_frame(ball.id, turning=True)


def test_a_turning_force_left_out_of_the_count_fails_the_step(monkeypatch):
    scene, ride, ball = merry_go_round()
    scene.set_frame(ride.id, turning=True)
    scene.step()
    from physics.rotation import frames as turning_frames

    made = turning_frames.forces

    def without_coriolis(*args):
        found = made(*args)
        found["Coriolis"] = 0.0 * found["Coriolis"]
        return found

    monkeypatch.setattr(turning_frames, "forces", without_coriolis)
    with pytest.raises(ValidationError, match="turning with it") as failure:
        scene.step()
    assert readings.assumptions_behind(failure.value) == ["A6.13"]


def test_the_merry_go_round_preset_reads_the_hand_worked_place_and_velocity_at_2_s():
    from simulation import presets

    scene = presets.load(presets.find_preset("BALL_ACROSS_A_MERRY_GO_ROUND"))
    assert scene.run()
    _, row = scene.frame_view()
    assert row["holds"]
    assert [c.value for c in row["x"]] == pytest.approx([-0.832294, -1.818595], abs=1e-6)
    assert [c.value for c in row["v"]] == pytest.approx([-2.650889, -0.986301], abs=1e-6)
    assert [c.value for c in row["fictitious"]["centrifugal"]] == pytest.approx(
        [-0.416147, -0.909297], abs=1e-6
    )


def test_foucaults_plane_turns_at_the_earths_spin_times_sin_latitude_beside_blumenau():
    import math

    from simulation import presets
    from simulation.presets.tier6 import plane_turning

    preset = presets.find_preset("FOUCAULT_PENDULUM_AT_BLUMENAU")
    scene = presets.load(preset)
    assert scene.run()
    rate = plane_turning(scene)  # anticlockwise in the south, -Ω sin λ
    hourly = 180.0 / math.pi * 3600.0
    assert rate.value * hourly == pytest.approx(6.810, abs=1e-3)
    assert rate.radius * hourly < 0.1
    assert [row["verdict"] for row in readings.evidence(scene, preset)] == ["agrees"] * 4
    _, bob = scene.frame_view()
    assert bob["holds"] and abs(bob["a"][0].value) > 0.2  # the string's pull counted
    scene.set_fictitious_forces(False)  # the Coriolis force, across the swing, left out
    _, bob = scene.frame_view()
    assert not bob["holds"] and bob["unexplained"][1].value == pytest.approx(-1.13318e-5, 1e-5)


def test_the_blumenau_bob_on_its_spring_has_the_oscillators_calculator_in_every_reading():
    """A9.25: a body held by the oscillator has a closed form, so each reading that asks the
    scene for the calculator's state of a body with a calculator reading gets one."""
    import csv
    import io

    from simulation import presets

    scene = presets.load(presets.find_preset("FOUCAULT_PENDULUM_AT_BLUMENAU"))
    assert scene.run()
    bob = next(o for o in scene.objects() if o.name == "Bob")
    assert scene.reading(bob.id).calculator_x is not None
    samples = readings.calculator_samples(scene, bob.id, count=5)
    now = scene.reading(bob.id)
    assert samples[-1][1][0] == pytest.approx(now.calculator_x[0].value, abs=1e-12)
    history = readings.error_history(scene, bob.id)
    assert len(history) == len(scene.trace(bob.id).time)
    last = history[-1]["x_error"][0]
    assert abs(last["value"]) <= last["radius"]  # the run agrees with the closed form
    rows = list(csv.DictReader(io.StringIO(readings.history_csv(scene))))
    assert {row["name"] for row in rows} == {"Floor", "Bob"}
    with pytest.raises(ValueError, match="began by this moment"):  # before the first stretch
        scene.calculator_state(bob.id, decimal("-1", SECOND))


def _blumenau_pushed_midway(push):
    """Blumenau's bob run to 0.25 s, a 1 N push set on it along `push`, then run on to 0.5 s."""
    from simulation import presets

    scene = presets.load(presets.find_preset("FOUCAULT_PENDULUM_AT_BLUMENAU"))
    bob = next(o for o in scene.objects() if o.name == "Bob")
    scene.stop_at_time(decimal("0.25", SECOND))
    assert scene.run()
    scene.set_force(bob.id, "push", push)
    scene.stop_at_time(decimal("0.5", SECOND))
    assert scene.run()  # the A9.25 check finds the run on the new stretch's form
    return scene, bob


def test_a_force_set_on_the_blumenau_bob_during_the_run_begins_a_new_stretch_of_its_form():
    """A9.25: a force set on a held body changes its balance, so its closed form begins a new
    stretch from its own state; the moments before read the stretch that held then (A0.32).
    With the old stretch kept on, the check of A9.25 refused the run two steps after the push."""
    scene, bob = _blumenau_pushed_midway(Vector2(decimal("1", NEWTON), 0.0 * NEWTON))
    assert scene.agrees_with_calculator(bob.id)
    history = readings.error_history(scene, bob.id)
    assert len(history) == len(scene.trace(bob.id).time)
    for row in history:
        assert abs(row["x_error"][0]["value"]) <= row["x_error"][0]["radius"]
    before = scene.calculator_state(bob.id, decimal("0.1", SECOND))[0][0]
    after = scene.calculator_state(bob.id, decimal("0.4", SECOND))[0][0]
    assert before.value != after.value


def test_a_sideways_push_ends_the_blumenau_bobs_form_and_the_readings_keep_the_stretch_before():
    """A9.25: a push off the line ends the closed form; the stretch before the push is kept,
    so the error history and the samples read it, and the CSV leaves the cells after it blank."""
    import csv
    import io

    scene, bob = _blumenau_pushed_midway(Vector2(0.0 * NEWTON, decimal("1", NEWTON)))
    assert scene.reading(bob.id).calculator_x is None
    history = readings.error_history(scene, bob.id)
    assert 0 < len(history) < len(scene.trace(bob.id).time)
    assert max(row["time"] for row in history) <= 0.25 + 1e-9
    assert readings.calculator_samples(scene, bob.id, 5)
    rows = [r for r in csv.DictReader(io.StringIO(readings.history_csv(scene)))
            if r["name"] == "Bob"]  # fmt: skip
    assert rows[0]["calculator_x_m"] != "" and rows[-1]["calculator_x_m"] == ""


def test_an_edit_made_on_the_drawing_from_a_turning_frame_reaches_the_scene_as_it_was_read():
    """A6.13: x = X + R x', v = V + R (v' + w k x x'), a = A + R (a' - w^2 x' + 2 w k x v' +
    alpha k x x') and F = R F' undo what the drawing reads, for a ride that is itself pushed
    and driven, so that X, V, A, theta, w and alpha are all unlike zero."""
    scene, ride, ball = merry_go_round(torque="400")
    scene.set_force(ride.id, "push", Vector2(decimal("300", NEWTON), decimal("-100", NEWTON)))
    scene.set_force(ball.id, "wind", Vector2(decimal("0.4", NEWTON), decimal("0.3", NEWTON)))
    scene.set_frame(ride.id, turning=True)
    for _ in range(60):
        scene.step()
    seen = chosen_frames.drawn(scene)[ball.id]
    reading = scene.reading(ball.id)
    for role, drawn, held in (("position", "x", reading.x), ("velocity", "v", reading.v),
                              ("acceleration", "a", reading.a)):  # fmt: skip
        back = chosen_frames.in_scene(scene, ball.id, role, seen[drawn])
        for found, was in zip(back, held):
            assert found.value == pytest.approx(was.value, abs=1e-9)
            assert found.lower <= was.value <= found.upper  # within the ranges the reading carries
    wind = scene.forces(ball.id)["wind"]
    back = chosen_frames.in_scene(scene, ball.id, "force", chosen_frames.along(scene, wind))
    assert [part.value for part in back] == pytest.approx([part.value for part in wind], abs=1e-12)
    assert abs(seen["x"][0].value - reading.x[0].value) > 0.1  # the drawing is not the scene
    with pytest.raises(ValueError, match="position, velocity, acceleration or force"):
        chosen_frames.in_scene(scene, ball.id, "mass", seen["x"])


def test_a_path_drawn_from_the_frame_ends_where_the_body_is_drawn_now():
    scene, ride, ball = merry_go_round(torque="400")
    scene.set_frame(ride.id, turning=True)
    for _ in range(50):
        scene.step()
    last = len(scene.trace(ball.id).time) - 1
    places = chosen_frames.path(scene, ball.id, [0, last // 2, last])
    here = chosen_frames.drawn(scene)[ball.id]["x"]
    assert [p.value for p in places[0]] == pytest.approx(
        [-2.0, 0.0]
    )  # the ride starts at theta = 0
    for drawn_now, then in zip(here, places[-1]):  # the calculator's angle and the simulated one
        assert max(drawn_now.lower, then.lower) <= min(
            drawn_now.upper, then.upper
        )  # agree in range


def test_foucaults_sine_law_at_the_observatoire_stands_below_his_one_bound_of_1851():
    import math

    from simulation import presets
    from simulation.datasets import find
    from simulation.presets.tier6 import plane_turning

    preset = presets.find_preset("FOUCAULT_PENDULUM_AT_THE_OBSERVATOIRE")
    scene = presets.load(preset)
    assert scene.run()
    rate = plane_turning(scene)  # clockwise in the north, -Ω sin λ
    hourly = 180.0 / math.pi * 3600.0
    assert rate.value * hourly == pytest.approx(-11.3234, abs=1e-4)
    assert rate.radius * hourly < 0.02
    [row] = readings.evidence(scene, preset)
    assert row["verdict"] == "allowed" and row["basis"] == "upper limit"
    assert row["separation"] == pytest.approx(0.7549, abs=1e-4)  # 11.3234 over 15 deg/h
    dataset = find("FOUCAULT_1851")
    latitude = dataset["The Observatoire's latitude, degrees north"].value
    assert latitude.value == pytest.approx(48 + 50 / 60 + 11 / 3600, abs=1e-12)
    for measurement in dataset.measurements.values():
        assert measurement.source.citation and measurement.source.where and measurement.source.url
    assert not any("sine" in label for label in dataset.measurements)  # a theory has no row
    scene.set_fictitious_forces(False)
    _, bob = scene.frame_view()
    assert not bob["holds"] and bob["unexplained"][1].value == pytest.approx(4.72199e-6, 1e-5)


def test_the_other_frames_axes_through_time_turn_by_the_rides_angle_either_way_round():
    """A6.13: drawn from the ground the ride's axes stand at theta(t) and its origin at X(t);
    drawn from the ride the ground's axes stand at -theta(t), and its origin at R^T (0 - X)."""
    scene, ride, ball = merry_go_round(torque="400")
    scene.set_force(ride.id, "push", Vector2(decimal("300", NEWTON), decimal("-100", NEWTON)))
    scene.set_frame(ride.id, turning=True)
    for _ in range(50):
        scene.step()
    last = len(scene.trace(ride.id).time) - 1
    indices = [0, last // 2, last]
    ground = readings.frame_axes(scene, indices, from_frame=False)
    ride_s = readings.frame_axes(scene, indices, from_frame=True)
    assert [row[0] for row in ground] == readings.sample_times(scene, ride.id, indices)
    assert ground[0][2] == pytest.approx(0.0) and ground[-1][2] > 0.1  # turning up
    track = scene.trace(ride.id)
    for (t, origin, angle), (_, there, minus) in zip(ground, ride_s):
        assert minus == pytest.approx(-angle)
        i = readings.sample_times(scene, ride.id, range(last + 1)).index(t)
        assert origin == pytest.approx((track.column("x", 0)[i], track.column("x", 1)[i]))
        c, s = math.cos(angle), math.sin(angle)  # R^T (-X) = (c, -s; s, c) applied to -X
        assert there == pytest.approx(
            (-(c * origin[0] + s * origin[1]), -(-s * origin[0] + c * origin[1])), abs=1e-9
        )
    scene.set_frame(ride.id, turning=False)  # axes parallel to the scene's: no angle
    flat = readings.frame_axes(scene, indices, from_frame=True)
    assert {row[2] for row in flat} == {0.0}
    assert flat[-1][1] == pytest.approx((-ground[-1][1][0], -ground[-1][1][1]))


def test_foucaults_plane_on_a_turntable_turns_at_minus_the_spin_and_its_explainer_builds_the_scene():
    import re

    from mathematics.core import quantity
    from mathematics.core import units_rotation as units
    from simulation import presets
    from simulation.presets.tier6 import plane_turning

    preset = presets.find_preset("FOUCAULT_PENDULUM_ON_A_TURNTABLE")
    assert preset.stacked and preset.view == "plane"
    scene = presets.load(preset)
    assert scene.run()
    rate = plane_turning(scene)  # the bearing's turning in the turntable's frame
    assert rate.value == pytest.approx(-0.3, abs=1e-9) and rate.radius < 0.01
    _, bob = scene.frame_view()
    assert bob["holds"] and bob["x"][0].value == pytest.approx(-0.0189871, abs=1e-6)
    [code] = re.findall(r"```python\n(.*?)```", preset.explainer, re.DOTALL)
    names = {n: getattr(quantity, n) for n in quantity.__all__}
    names.update(Vector2=Vector2, shapes=shapes, NEWTON=NEWTON, KILOGRAM=KILOGRAM, METRE=METRE)
    names.update(RADIAN_PER_SECOND=units.RADIAN_PER_SECOND)
    by_hand = Scene()
    exec(code, {"scene": by_hand, **names})
    assert readings.snapshot(by_hand) == readings.snapshot(presets.load(preset))


def test_the_merry_go_round_explainer_numbers_are_read_in_the_ride_at_half_and_1_5_s():
    """The three-axes explainer's numbers, read from the frame at the moments it names (A6.13)."""
    from simulation import presets

    preset = presets.find_preset("BALL_ACROSS_A_MERRY_GO_ROUND")
    assert preset.stacked and preset.shows == ("velocity", "acceleration", "forces")
    scene = presets.load(preset)
    for moment, place, velocity in (
        (0.5, (-0.877583, 0.479426), (2.23459, -0.0812685)),
        (1.5, (0.0707372, -0.997495), (-0.856021, -2.06573)),
    ):
        assert not scene.run(limit=decimal(str(moment), SECOND))  # stops at the moment named
        assert readings.snapshot(scene)["time"]["value"] == pytest.approx(moment, abs=1e-9)
        _, row = scene.frame_view()
        assert [c.value for c in row["x"]] == pytest.approx(place, abs=1e-5)
        assert [c.value for c in row["v"]] == pytest.approx(velocity, abs=1e-5)


def test_the_turntable_stack_reads_each_place_turned_back_by_the_turntables_angle():
    """A6.13: read from the turntable, a place is R^T(theta) x, with theta the turntable's angle
    then, which is omega t; drawn from the ground, the turntable's axes stand at that theta."""
    from simulation import presets

    scene = presets.load(presets.find_preset("FOUCAULT_PENDULUM_ON_A_TURNTABLE"))
    assert scene.run()
    bob = next(b for b in scene.objects() if b.name == "Bob")
    floor = next(b for b in scene.objects() if b.name == "Turntable")
    trace, turns = scene.trace(bob.id), scene.trace(floor.id)
    assert len(trace.time) == len(turns.time)  # one index names one moment in both traces
    last = len(trace.time) - 1
    indices = [0, last // 3, last]
    ground = readings.frame_axes(scene, indices, from_frame=False)
    places = readings.frame_path(scene, bob.id, indices)
    for (t, _, angle), (x, y), i in zip(ground, places, indices):
        assert t == pytest.approx(trace.time[i], abs=1e-12)
        assert angle == pytest.approx(0.3 * t, abs=1e-6)  # omega t, from the turning calculator
        gx, gy = trace.column("x", 0)[i], trace.column("x", 1)[i]
        c, s = math.cos(angle), math.sin(angle)
        assert (x, y) == pytest.approx((c * gx + s * gy, -s * gx + c * gy), abs=1e-9)
    assert places[-1][0] != pytest.approx(trace.column("x", 0)[last], abs=1e-6)  # turned by 3 rad
