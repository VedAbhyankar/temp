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

from mathematics.core.quantity import (
    METRE,
    METRE_PER_SECOND,
    METRE_PER_SECOND_SQUARED,
    SECOND,
    decimal,
)
from simulation.observables import readings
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
    rocket = scene.add_object("Rocket", x=0.0 * METRE, v=0.0 * MS, a=0.0 * MS2)
    scene.schedule_acceleration(
        rocket.id, 0.0 * SECOND, decimal("20", MS2), until=decimal("10", SECOND)
    )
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


# --- the potential and the field over the plane (A5.12) ----------------------------------------


def _plane(*values, unit=METRE):
    from mathematics.geometry.vector import Vector

    return Vector(*(value * unit for value in values))


def _two_masses(metric="euclidean", formulation="force"):
    """A 6e24 kg body at the origin and a 1e3 kg body 10 000 km along x, pulling each other."""
    from mathematics.core.units_dynamics import KILOGRAM

    scene = Scene(axes=2)
    earth = scene.add_body("Earth", x=_plane(0, 0), v=_plane(0, 0, unit=MS), mass=6e24 * KILOGRAM)
    probe = scene.add_body("Probe", x=_plane(1e7, 0), v=_plane(0, 0, unit=MS), mass=1e3 * KILOGRAM)
    scene.set_metric(metric)
    scene.set_gravitation(True)
    scene.set_formulation("gravitation", formulation)
    return scene, earth, probe


def test_a_uniform_fields_potential_is_minus_g_dot_x_and_its_field_g_at_every_node():
    # Earth's 9.8 m/s^2 down: phi = -g . x = 9.8 y J/kg, zero at the origin, and g the same
    # at every node; the samples are plain data, a row per y, a value per x.
    scene = Scene(axes=2)
    scene.set_gravity(_plane(0, -9.8, unit=MS2))
    samples = readings.field_samples(scene, [(-10.0, 10.0), (0.0, 50.0)], (5, 6))

    assert json.loads(json.dumps(samples)) == samples
    assert samples["xs"] == [-10.0, -5.0, 0.0, 5.0, 10.0] and samples["ys"][-1] == 50.0
    assert len(samples["phi"]) == 6 and all(len(row) == 5 for row in samples["phi"])
    assert samples["phi_unit"] == "m^2/s^2" and samples["g_unit"] == "m/s^2"  # J/kg, N/kg
    for y, row in zip(samples["ys"], samples["phi"]):
        assert all(abs(phi - 9.8 * y) < 1e-9 for phi in row)
    assert all(g == [0.0, -9.8] for row in samples["g"] for g in row)
    assert samples["g_range"] == [9.8, 9.8] and samples["undefined"] == []
    assert samples["acting"] == ["uniform field"]
    only = readings.field_samples(scene, [(0.0, 1.0), (0.0, 1.0)], 2, potential=False)
    assert all(phi is None for row in only["phi"] for phi in row)
    assert readings.field_samples(Scene(), [(0.0, 1.0), (0.0, 1.0)], 2) is None  # a line


def test_a_point_mass_pulls_toward_itself_as_g_m_over_r_squared_and_has_no_value_on_itself():
    # 20 000 km from a 6e24 kg body, phi = -G M / r = -2.00e7 J/kg and |g| = G M / r^2 = 1.00
    # m/s^2 toward it (the 1000 kg probe adds a part in 1e21). On top of the body there is
    # neither: r is zero there, and the node reads None with the reason.
    scene, earth, probe = _two_masses()
    samples = readings.field_samples(scene, [(-2e7, 2e7), (-2e7, 2e7)], 3)

    assert samples["phi"][1][1] is None and samples["g"][1][1] is None
    assert samples["undefined"]  # the reason the middle node has no value
    phi, g, size = samples["phi"][1][0], samples["g"][1][0], samples["g_size"][1][0]
    assert abs(phi + 6.6743e-11 * 6e24 / 2e7) < 1e-3 * abs(phi)
    assert abs(size - 6.6743e-11 * 6e24 / 4e14) < 1e-3 * size
    assert g[0] > 0.0 and abs(g[1]) < 1e-12 * size  # at (-2e7, 0) it points along +x, inward
    assert samples["phi_radius"][1][0] > 0.0  # G's own range carried through


def test_on_a_kink_of_the_taxicab_metric_the_field_has_no_value_and_the_potential_has():
    # In taxicab space the potential's gradient has no value where a component of the
    # separation is zero (A5.17): on the line x = 0 through the body, phi is read and g is
    # not, and the reason says why.
    scene, earth, probe = _two_masses("manhattan", "potential")
    samples = readings.field_samples(scene, [(-2e7, 2e7), (1e6, 3e6)], (3, 2))

    for row_phi, row_g in zip(samples["phi"], samples["g"]):
        assert row_phi[1] is not None and row_g[1] is None
        assert row_g[0] is not None and row_g[2] is not None
    assert any("slope" in reason for reason in samples["undefined"])


def test_the_field_key_changes_with_what_the_field_depends_on_alone():
    # A uniform field is the same at every moment, wherever its bodies go; gravitation's
    # field moves with its members.
    from mathematics.core.units_dynamics import KILOGRAM

    falling = Scene(axes=2)
    falling.set_gravity(_plane(0, -9.8, unit=MS2))
    falling.add_body("Ball", x=_plane(0, 10), v=_plane(1, 0, unit=MS), mass=1.0 * KILOGRAM)
    before = readings.field_key(falling)
    for _ in range(10):
        falling.step()
    assert readings.field_key(falling) == before

    scene, earth, probe = _two_masses()
    scene.set_velocity(probe.id, _plane(0, 6000, unit=MS))
    before = readings.field_key(scene)
    scene.step()
    assert readings.field_key(scene) != before


def test_in_space_the_grid_lies_in_the_plane_named_and_g_has_every_component():
    # The plane y = 10 m in Earth's field, 9.8 m/s^2 down: phi = 98 J/kg at every node of
    # it, and g = (0, -9.8, 0); in the plane z = 0 phi grows with y as in a flat scene.
    scene = Scene(axes=3)
    scene.set_gravity(_plane(0, -9.8, 0, unit=MS2))
    level = readings.field_samples(scene, [(-5.0, 5.0), (-5.0, 5.0)], 3, across=10.0, plane=(0, 2))
    assert level["plane"] == [0, 2] and level["across"] == 10.0
    assert all(abs(phi - 98.0) < 1e-9 for row in level["phi"] for phi in row)
    assert all(g == [0.0, -9.8, 0.0] for row in level["g"] for g in row)
    upright = readings.field_samples(scene, [(0.0, 1.0), (0.0, 10.0)], 2)
    assert [row[0] for row in upright["phi"]] == [0.0, 98.0]
    flat = Scene(axes=2)
    try:
        readings.field_samples(flat, [(0.0, 1.0), (0.0, 1.0)], 2, plane=(0, 2))
    except ValueError as refusal:
        assert "(0, 1)" in str(refusal)
    else:
        raise AssertionError("a flat scene has the plane (0, 1) alone")


def test_a_run_compared_with_snapshots_reaches_the_stop_of_a_scene_whose_bodies_are_an_action_systems():
    """The catalogue's pendulum is written by the action's rows, so the scene lists no body of its own: its compared
    run, kept in snapshots for recorded play, still steps to the stop at 2 s (it ended after the first stretch of 64
    steps, at 0.064 s)."""
    from pathlib import Path

    from simulation.language.analysis import run as language_run

    path = Path(__file__).resolve().parents[1] / "worlds" / "action" / "catalog" / "PENDULUM.scene"
    built = language_run.build(path.read_text(encoding="utf-8"), file=str(path), folder=path.parent)
    assert built.ok and not built.scene.objects()
    [run] = readings.compare_step_sizes(built.scene, [built.scene.step_size], snapshots=8)
    assert run["scene"].stopped
    assert abs(run["time"]["value"] - 2.0) < 1e-9


def _cruise(stop_s):
    scene = Scene()
    scene.set_step_size(decimal("100", SECOND))
    scene.add_object("Probe", decimal("0", METRE), decimal("3", METRE_PER_SECOND),
                     decimal("0", METRE_PER_SECOND_SQUARED))  # fmt: skip
    scene.stop_at_time(decimal(str(stop_s), SECOND))
    return scene


def test_a_run_compared_to_a_stop_at_a_time_past_the_limit_reaches_the_stop():
    """A probe cruising at 3 m/s stops at 5000 s, past the 1000 s that ends a wait for a watch: the compared run steps
    to the stop (it ended at 1000 s, and the window previewed and played a fifth of the run)."""
    for snapshots in (0, 4):
        [run] = readings.compare_step_sizes(_cruise(5000), [decimal("100", SECOND)], snapshots=snapshots)
        assert run["stopped"] and abs(run["time"]["value"] - 5000.0) < 1e-9


def test_a_run_compared_in_stretches_is_given_up_when_asked():
    import pytest

    asked = []

    def cancelled():
        asked.append(1)
        return len(asked) > 1

    with pytest.raises(readings.RunCancelled):
        readings.compare_step_sizes(_cruise(500000), [decimal("100", SECOND)], snapshots=4, cancelled=cancelled)
    assert len(asked) == 2
