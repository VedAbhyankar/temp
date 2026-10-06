"""What a scene reads as: plain records for a person, a file, or the sandbox.

At any moment a scene reads as a snapshot: the time, the step size, and each
body's position, velocity and acceleration beside the calculator's, every
value with its unit and its error range, and whether the two agree. The
snapshot is plain data, so it can be written out as JSON, and a whole run can
be written out as CSV, a row per body per step, with the unit in every column
heading. Each event reads with what was asked ("Ball reaches x = 0 m"), when it
was noticed, its proven window, the calculator's moment and the verdict.

The spec's third Tier 0 scenario runs here too. The same dropped ball, run at
a 0.1 s step and at a 0.05 s step: the landing is noticed at 2.10 s and at
2.05 s, so halving the step changes the answer; both runs still hold the
calculator's 2.0203 s inside their proven windows. The scene compared stays
where it was.

The calculator's curve for a body follows the same history as the body: for a
rocket burning at 20 m/s^2 for 10 s and then coasting, it reads 1000 m and
200 m/s at 10 s, and 2510 m and 102 m/s at 20 s. And the assumptions held
are the engine's and the simulation's together.
"""

import csv
import io
import json

from engine.tier0_kinematics_scalar.quantity import (
    METRE,
    METRE_PER_SECOND,
    METRE_PER_SECOND_SQUARED,
    SECOND,
    decimal,
)
from simulation import readings
from simulation.scene import Scene

MS, MS2 = METRE_PER_SECOND, METRE_PER_SECOND_SQUARED
G = decimal("-9.8", MS2)


def dropped_ball(step):
    scene = Scene(step_size=decimal(step, SECOND))
    ball = scene.add_object("Ball", x=decimal("20", METRE), v=0.0 * MS, a=G)
    scene.stop_when(scene.watch_position(ball.id, 0.0 * METRE))
    return scene, ball


def test_a_snapshot_is_plain_data_every_value_with_its_unit_and_range():
    scene, ball = dropped_ball("0.01")
    for _ in range(100):
        scene.step()
    state = readings.snapshot(scene)

    assert json.loads(json.dumps(state)) == state  # plain data, writable as JSON
    assert state["time"]["unit"] == "s" and abs(state["time"]["value"] - 1.0) < 1e-12
    assert state["step_size"] == {
        "value": 0.01,
        "radius": state["step_size"]["radius"],
        "unit": "s",
    }
    [body] = state["objects"]
    assert (body["id"], body["name"], body["color"]) == (ball.id, "Ball", ball.color)
    assert (body["x"]["unit"], body["v"]["unit"], body["a"]["unit"]) == ("m", "m/s", "m/s^2")
    assert body["calculator_x"]["unit"] == "m" and body["calculator_v"]["unit"] == "m/s"
    assert body["x"]["radius"] > 0.0  # Euler's declared error, carried with the value
    assert body["agrees"] is True
    assert state["stop"] == "when Ball reaches x = 0 m"


def test_events_read_with_what_was_asked_the_window_the_calculator_and_the_verdict():
    scene, _ = dropped_ball("0.001")
    scene.run()
    [event] = readings.event_rows(scene)

    assert event["watch"] == "Ball reaches x = 0 m" and event["number"] == 1
    assert abs(event["noticed"]["value"] - 2.021) < 1e-9
    window = event["window"]
    assert window["value"] - window["radius"] <= event["calculator"]["value"]
    assert event["calculator"]["value"] <= window["value"] + window["radius"]
    assert event["validated"] is True and event["reason"] == ""
    [body] = event["bodies"]
    assert body["name"] == "Ball" and body["v_window"]["unit"] == "m/s"


def test_watch_labels_say_what_is_asked():
    scene = Scene()
    car = scene.add_object("Car", x=0.0 * METRE, v=30.0 * MS, a=-6.0 * MS2)
    van = scene.add_object("Van", x=10.0 * METRE, v=0.0 * MS, a=0.0 * MS2)

    assert (
        readings.watch_label(scene, scene.watch_velocity(car.id, 0.0 * MS))
        == "Car reaches v = 0 m/s"
    )
    assert (
        readings.watch_label(scene, scene.watch_position(van.id, -2.5 * METRE))
        == "Van reaches x = -2.5 m"
    )
    assert readings.watch_label(scene, scene.watch_meeting(car.id, van.id)) == "Car meets Van"
    scene.stop_at_time(decimal("10", SECOND))
    assert readings.stop_label(scene) == "at t = 10 s"
    scene.clear_stop()
    assert readings.stop_label(scene) == "none"


def test_halving_the_step_moves_the_noticed_landing_and_every_run_is_still_validated():
    scene, _ = dropped_ball("0.1")
    runs = readings.compare_step_sizes(scene, [decimal("0.1", SECOND), decimal("0.05", SECOND)])

    coarse, fine = runs
    assert abs(coarse["events"][0]["noticed"]["value"] - 2.10) < 1e-9
    assert abs(fine["events"][0]["noticed"]["value"] - 2.05) < 1e-9
    assert coarse["stopped"] and fine["stopped"]
    assert coarse["events"][0]["validated"] and fine["events"][0]["validated"]
    assert abs(coarse["events"][0]["calculator"]["value"] - 2.0203050891) < 1e-9
    assert (
        scene.time.value == 0.0 and readings.event_rows(scene) == []
    )  # the scene compared stayed put


def test_the_calculator_curve_follows_the_same_history_as_the_body():
    scene = Scene(step_size=decimal("0.01", SECOND))
    rocket = scene.add_object("Rocket", x=0.0 * METRE, v=0.0 * MS, a=decimal("20", MS2))
    scene.schedule_acceleration(rocket.id, decimal("10", SECOND), G)
    scene.run(limit=decimal("20", SECOND))
    curve = readings.calculator_curve(
        scene, rocket.id, [decimal("10", SECOND), decimal("20", SECOND)]
    )

    (t1, x1, v1), (t2, x2, v2) = curve
    assert (
        abs(x1["value"] - 1000.0) <= x1["radius"] + 1e-9
        and abs(v1["value"] - 200.0) <= v1["radius"] + 1e-9
    )
    assert (
        abs(x2["value"] - 2510.0) <= x2["radius"] + 1e-9
        and abs(v2["value"] - 102.0) <= v2["radius"] + 1e-9
    )
    assert t1["unit"] == "s" and x1["unit"] == "m" and v1["unit"] == "m/s"


def test_a_run_writes_out_as_csv_a_row_per_body_per_step_with_units_in_the_headings():
    scene = Scene(step_size=decimal("0.01", SECOND))
    ball = scene.add_object("Ball", x=decimal("20", METRE), v=0.0 * MS, a=G)
    scene.add_object("Car", x=0.0 * METRE, v=0.0 * MS, a=decimal("2", MS2))
    for _ in range(50):
        scene.step()
    rows = list(csv.DictReader(io.StringIO(readings.history_csv(scene))))

    assert len(rows) == 2 * 51
    assert set(rows[0]) == set(readings.HISTORY_COLUMNS) == {
        "object", "name", "time_s", "time_radius_s", "x_m", "x_radius_m",
        "v_m_per_s", "v_radius_m_per_s", "a_m_per_s2", "a_radius_m_per_s2",
        "calculator_x_m", "calculator_x_radius_m",
        "calculator_v_m_per_s", "calculator_v_radius_m_per_s",
    }  # fmt: skip
    last_ball = [row for row in rows if row["object"] == ball.id][-1]
    trace = scene.trace(ball.id)
    assert float(last_ball["x_m"]) == trace.x[-1] and float(last_ball["time_s"]) == trace.time[-1]
    x, x_radius = float(last_ball["x_m"]), float(last_ball["x_radius_m"])
    calculator_x = float(last_ball["calculator_x_m"])
    assert abs(x - calculator_x) <= x_radius + float(last_ball["calculator_x_radius_m"])


def test_the_assumptions_held_are_the_engines_and_the_simulations():
    entries = readings.assumptions_held()
    ids = [entry["id"] for entry in entries]

    assert {"A0.1", "A0.2", "A0.3", "A0.4", "A0.5", "A0.21", "A0.22", "A0.38"} <= set(ids)
    assert len(ids) == len(set(ids))
    for entry in entries:
        assert entry["layer"] in ("engine", "simulation")
        assert entry["statement"] and entry["enforced_by"] and entry["checked_by"]


def test_every_row_of_a_run_with_a_jump_agrees_with_the_calculator_the_jump_on_two_rows():
    scene, ball = dropped_ball("0.01")
    for _ in range(30):
        scene.step()
    scene.set_position(ball.id, 50.0 * METRE)  # lifted by hand mid-fall
    for _ in range(30):
        scene.step()
    rows = list(csv.DictReader(io.StringIO(readings.history_csv(scene))))

    assert len(rows) == 1 + 30 + 1 + 30  # the start, the steps, and the jump's second sample
    jump = [row for row in rows if abs(float(row["time_s"]) - 0.3) < 1e-9]
    assert len(jump) == 2 and float(jump[0]["x_m"]) < 20.0 and float(jump[1]["x_m"]) == 50.0
    for row in rows:
        for simulated, calculated in (
            ("x_m", "calculator_x_m"),
            ("v_m_per_s", "calculator_v_m_per_s"),
        ):
            gap = abs(float(row[simulated]) - float(row[calculated]))
            radius = (
                row[simulated.replace("_m", "_radius_m", 1)]
                if simulated == "x_m"
                else row["v_radius_m_per_s"]
            )
            calculator_radius = row[calculated.replace("_m", "_radius_m", 1)]
            assert gap <= float(radius) + float(calculator_radius)


def test_the_error_history_shows_eulers_error_growing_as_half_a_t_dt_inside_its_declared_range():
    # A car from rest at 2 m/s^2, stepped every 0.1 s: forward Euler's position lags
    # the exact one by 1/2 a t dt, 0.5 m at 5 s and 1 m at 10 s, growing in proportion
    # to the time; the range the step declares is that error, so it always holds the
    # exact position; the velocity is exact, its error rounding alone.
    scene = Scene(step_size=decimal("0.1", SECOND))
    car = scene.add_object("Car", x=0.0 * METRE, v=0.0 * MS, a=decimal("2", MS2))
    for _ in range(100):
        scene.step()
    rows = readings.error_history(scene, car.id)

    assert len(rows) == 101 and rows[0]["x_error"][0]["value"] == 0.0
    for row in rows:
        [x_error], [v_error] = row["x_error"], row["v_error"]
        expected = -0.5 * 2.0 * row["time"] * 0.1  # behind the exact motion
        assert abs(x_error["value"] - expected) < 1e-9
        assert abs(x_error["value"]) <= x_error["radius"]  # the declared range holds it
        assert abs(v_error["value"]) < 1e-12
    assert abs(rows[50]["x_error"][0]["value"] + 0.5) < 1e-9
    assert abs(rows[100]["x_error"][0]["value"] + 1.0) < 1e-9
