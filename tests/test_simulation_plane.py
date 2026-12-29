"""The simulation at Tier 1: scenes of two or three axes.

A scene states its number of axes: one (Tier 0's line), two (a flat scene,
x along and y up) or three (z across). Bodies in a flat or solid scene move by
Tier 1's Particle, and everything Tier 0's scene does it does axis by axis:
one clock, every step checked against the calculator on every axis, events
noticed, proven and validated. A watch now names its axis: when does the ball
reach y = 0, when is its upward velocity zero, when do the dart and the monkey
line up along x?

A ball launched at 20 m/s, 45 degrees up, tops out 10.2 m up after 1.443 s and
lands 40.8 m away after 2.886 s. Balls launched at 30 and 60 degrees land at
one place, 35.35 m away, at 2.041 s and 3.535 s. The hunter's dart, aimed
straight at a monkey 20 m away and 10 m up who lets go of the branch at the
shot, reaches it after 1 s: both have fallen 4.9 m, and they meet 5.1 m up. A
kick turned 30 degrees round lands in a solid scene 40.8 m away. A boat seen
from a float drifting with the current moves straight across at 4 m/s.

The readings give every body axis by axis, each component with its range, its
length, and its telemetry; the motion of one body seen from another; and a
whole run as CSV, a column per axis.
"""

import csv
import io
import json

import pytest

from mathematics.core.quantity import (
    DIMENSIONLESS,
    METRE,
    METRE_PER_SECOND,
    METRE_PER_SECOND_SQUARED,
    SECOND,
    DimensionError,
    agrees,
    decimal,
    quoted,
)
from physics.kinematics import vector_particle as particle_module
from mathematics.special.angles import degrees, polar, spherical
from mathematics.geometry.vector import AxisCountError, Vector, Vector2, Vector3
from mathematics.geometry.vector import agrees as vectors_agree
from registry_checks import missing_tests, numbered, uncited_enforcers
from simulation.observables import readings
from simulation.epistemic.assumptions import ASSUMPTIONS as TIER0_SIMULATION
from simulation.epistemic.assumptions import TIER1_ASSUMPTIONS
from simulation.scene import Scene, ValidationError

MS, MS2 = METRE_PER_SECOND, METRE_PER_SECOND_SQUARED
G = decimal("-9.8", MS2)
SPEED = decimal("20", MS)


def flat(*values, unit=METRE):
    return Vector(*(value * unit for value in values))


def falling(axes=2):
    return Vector(*([0.0 * MS2, G] + [0.0 * MS2] * (axes - 2)))


def launched(angle, step="0.001"):
    scene = Scene(step_size=decimal(step, SECOND), axes=2)
    ball = scene.add_object(
        "Ball", x=flat(0, 0), v=polar(SPEED, degrees(decimal(angle, DIMENSIONLESS))), a=falling()
    )
    return scene, ball


def test_a_ball_launched_at_45_degrees_tops_out_at_10_2m_and_lands_40_8m_away():
    scene, ball = launched("45")
    top = scene.watch_velocity(ball.id, 0.0 * MS, axis=1)
    landing = scene.watch_position(ball.id, 0.0 * METRE, axis=1)
    scene.stop_when(landing)

    assert scene.run()
    [peak], [down] = scene.occurrences(top), scene.occurrences(landing)
    assert peak.validated and down.validated
    assert agrees(peak.calculator, quoted("1.443", SECOND))
    assert agrees(peak.state_windows[ball.id][0][1], quoted("10.204", METRE))
    assert agrees(down.calculator, quoted("2.886", SECOND))
    position, _ = down.state_windows[ball.id]
    assert agrees(position[0], quoted("40.816", METRE))
    assert agrees(down.window, down.calculator)


def test_balls_launched_at_30_and_60_degrees_land_at_one_place_at_different_times():
    scene = Scene(step_size=decimal("0.001", SECOND), axes=2)
    landings = {}
    for angle in ("30", "60"):
        ball = scene.add_object(
            f"{angle} degrees", x=flat(0, 0),
            v=polar(SPEED, degrees(decimal(angle, DIMENSIONLESS))), a=falling(),
        )  # fmt: skip
        landings[angle] = (ball, scene.watch_position(ball.id, 0.0 * METRE, axis=1))
    scene.stop_when(landings["60"][1])
    assert scene.run()

    events = {angle: scene.occurrences(watch)[0] for angle, (_, watch) in landings.items()}
    assert all(event.validated for event in events.values())
    assert agrees(events["30"].calculator, quoted("2.041", SECOND))
    assert agrees(events["60"].calculator, quoted("3.535", SECOND))
    for angle, (ball, _) in landings.items():
        assert agrees(events[angle].state_windows[ball.id][0][0], quoted("35.35", METRE))


def test_the_dart_aimed_at_the_falling_monkey_hits_it_5_1m_up_after_1s():
    scene = Scene(step_size=decimal("0.001", SECOND), axes=2)
    dart = scene.add_object("Dart", x=flat(0, 0), v=flat(20, 10, unit=MS), a=falling())
    monkey = scene.add_object("Monkey", x=flat(20, 10), v=flat(0, 0, unit=MS), a=falling())
    lined_up = scene.watch_meeting(dart.id, monkey.id, axis=0)
    scene.stop_when(lined_up)

    assert scene.run()
    [event] = scene.occurrences(lined_up)
    assert event.validated and agrees(event.calculator, 1.0 * SECOND)
    dart_at, monkey_at = event.state_windows[dart.id][0], event.state_windows[monkey.id][0]
    assert agrees(dart_at[1], monkey_at[1])  # at one height when they line up: a hit
    assert agrees(dart_at[1], decimal("5.1", METRE))


def test_a_kick_turned_30_degrees_round_lands_40_8m_away_in_a_solid_scene():
    scene = Scene(step_size=decimal("0.001", SECOND), axes=3)
    kick = spherical(
        SPEED, degrees(decimal("45", DIMENSIONLESS)), degrees(decimal("30", DIMENSIONLESS))
    )
    ball = scene.add_object("Ball", x=flat(0, 0, 0), v=kick, a=falling(3))
    landing = scene.watch_position(ball.id, 0.0 * METRE, axis=1)
    scene.stop_when(landing)

    assert scene.run()
    [event] = scene.occurrences(landing)
    position, _ = event.state_windows[ball.id]
    assert event.validated
    assert agrees(position[0], quoted("35.348", METRE)) and agrees(
        position[2], quoted("20.408", METRE)
    )


def test_a_boat_seen_from_a_float_drifting_with_the_current_moves_straight_across():
    scene = Scene(step_size=decimal("0.01", SECOND), axes=2)
    current = flat(3, 0, unit=MS)
    float_ = scene.add_object("Float", x=flat(0, 0), v=current, a=flat(0, 0, unit=MS2))
    boat = scene.add_object(
        "Boat", x=flat(0, 0), v=current + flat(0, 4, unit=MS), a=flat(0, 0, unit=MS2)
    )
    far_bank = scene.watch_position(boat.id, decimal("100", METRE), axis=1)
    scene.stop_when(far_bank)
    assert scene.run()

    seen = readings.relative(scene, of=boat.id, seen_from=float_.id)
    assert [c["value"] for c in seen["velocity"]["components"]] == [0.0, 4.0]
    assert seen["speed"]["value"] == 4.0 and seen["speed"]["unit"] == "m/s"
    assert abs(seen["distance"]["value"] - 100.0) <= seen["distance"]["radius"] + 0.04
    [event] = scene.occurrences(far_bank)
    assert event.validated and agrees(event.calculator, 25.0 * SECOND)
    assert agrees(event.state_windows[boat.id][0][0], 75.0 * METRE)


def test_a_snapshot_of_a_flat_scene_reads_each_body_axis_by_axis_with_its_telemetry():
    scene, ball = launched("45", step="0.01")
    for _ in range(50):
        scene.step()
    state = readings.snapshot(scene)

    assert json.loads(json.dumps(state)) == state and state["axes"] == 2
    [body] = state["objects"]
    x = body["x"]
    assert x["unit"] == "m" and x["axes"] == 2 and len(x["components"]) == 2
    assert set(x["components"][0]) == {"value", "radius"} and x["magnitude"]["unit"] == "m"
    assert body["v"]["unit"] == "m/s" and body["a"]["unit"] == "m/s^2"
    assert list(body["telemetry"]) == ["position", "velocity", "acceleration", "speed"]
    assert body["telemetry"]["speed"]["unit"] == "m/s" and body["agrees"] is True
    reading = scene.reading(ball.id)
    assert vectors_agree(reading.x, reading.calculator_x) and vectors_agree(
        reading.v, reading.calculator_v
    )


def test_a_scene_states_its_number_of_axes_and_refuses_any_other():
    with pytest.raises(ValueError):
        Scene(axes=4)
    scene = Scene(axes=2)
    with pytest.raises(AxisCountError):
        scene.add_object("Ball", x=flat(0, 0, 0), v=flat(0, 0, 0, unit=MS), a=falling(3))
    with pytest.raises(TypeError):
        scene.add_object("Ball", x=0.0 * METRE, v=0.0 * MS, a=G)
    with pytest.raises(DimensionError):
        scene.add_object("Ball", x=flat(0, 0, unit=MS), v=flat(0, 0, unit=MS), a=falling())
    ball = scene.add_object("Ball", x=flat(0, 0), v=flat(0, 0, unit=MS), a=falling())
    with pytest.raises(ValueError):
        scene.watch_position(ball.id, 0.0 * METRE, axis=2)  # no third axis here
    with pytest.raises(ValueError):
        scene.watch_position(ball.id, 0.0 * METRE)  # which axis?
    line = Scene()
    body = line.add_object("Body", x=0.0 * METRE, v=0.0 * MS, a=0.0 * MS2)
    with pytest.raises(ValueError):
        line.watch_position(body.id, 1.0 * METRE, axis=1)


def test_every_step_checks_every_axis_against_the_calculator(monkeypatch):
    def overconfident_step(self, dt):
        self._x = self._x + self._v * dt
        self._v = self._v + self._a * dt

    scene, _ = launched("45", step="0.01")
    monkeypatch.setattr(particle_module.Particle, "step", overconfident_step)
    with pytest.raises(ValidationError):
        scene.step()


def test_edits_and_scheduled_changes_in_a_flat_scene_are_followed_by_the_calculator():
    scene, ball = launched("45", step="0.01")
    scene.schedule_acceleration(ball.id, decimal("1", SECOND), flat(1, -9.8, unit=MS2))
    for _ in range(150):
        scene.step()  # every step validated on every axis, through the change
    scene.set_velocity(ball.id, flat(5, 5, unit=MS))
    for _ in range(50):
        scene.step()
    reading = scene.reading(ball.id)
    assert vectors_agree(reading.x, reading.calculator_x)
    assert agrees(reading.a[0], 1.0 * MS2)
    scene.reset()
    assert vectors_agree(scene.reading(ball.id).x, flat(0, 0))


def test_watch_labels_name_the_axis():
    scene = Scene(axes=3)
    dart = scene.add_object("Dart", x=flat(0, 0, 0), v=flat(1, 1, 1, unit=MS), a=falling(3))
    monkey = scene.add_object("Monkey", x=flat(5, 5, 0), v=flat(0, 0, 0, unit=MS), a=falling(3))
    labels = [
        readings.watch_label(scene, scene.watch_position(dart.id, 0.0 * METRE, axis=1)),
        readings.watch_label(scene, scene.watch_velocity(dart.id, 0.0 * MS, axis=2)),
        readings.watch_label(scene, scene.watch_meeting(dart.id, monkey.id, axis=0)),
    ]
    assert labels == [
        "Dart reaches y = 0 m",
        "Dart reaches v_z = 0 m/s",
        "Dart meets Monkey along x",
    ]


def test_a_flat_run_writes_out_as_csv_with_a_column_per_axis():
    scene, ball = launched("45", step="0.01")
    for _ in range(20):
        scene.step()
    rows = list(csv.DictReader(io.StringIO(readings.history_csv(scene))))

    assert len(rows) == 21
    for column in ("x_m", "y_m", "y_radius_m", "v_x_m_per_s", "v_y_radius_m_per_s",
                   "a_y_m_per_s2", "calculator_y_m", "calculator_v_x_m_per_s"):  # fmt: skip
        assert column in rows[0], column
    assert "z_m" not in rows[0]
    trace = scene.trace(ball.id)
    assert float(rows[-1]["y_m"]) == trace.column("x", 1)[-1]


def test_a_graph_samples_the_calculator_on_every_axis():
    scene, ball = launched("45", step="0.01")
    for _ in range(100):
        scene.step()
    samples = readings.calculator_samples(scene, ball.id, count=3)

    t, x, v = samples[-1]
    assert abs(t - 1.0) < 1e-12 and len(x) == 2 and len(v) == 2
    assert abs(v[1] - (14.142135623730951 - 9.8)) < 1e-9


def test_step_sizes_compare_in_a_flat_scene():
    scene, ball = launched("45", step="0.1")
    scene.stop_when(scene.watch_position(ball.id, 0.0 * METRE, axis=1))
    coarse, fine = readings.compare_step_sizes(
        scene, [decimal("0.1", SECOND), decimal("0.05", SECOND)]
    )

    assert coarse["events"][0]["validated"] and fine["events"][0]["validated"]
    assert coarse["events"][0]["noticed"]["value"] > fine["events"][0]["noticed"]["value"]


def test_an_empty_scene_takes_its_number_of_axes_and_a_line_embeds_in_a_plane_and_back():
    scene = Scene()
    assert scene.axes == 1
    scene.set_axes(3)
    assert scene.axes == 3
    scene.set_axes(1)
    scene.add_object("Car", x=0.0 * METRE, v=decimal("6", MS), a=0.0 * MS2)
    scene.set_axes(2)  # A1.14, re-opened at Stop 1: a line's body moves along x of a plane, zero on y
    assert scene.axes == 2
    car = scene.objects()[0]
    assert car.particle.v.components[0].value == 6.0 and car.particle.v.components[1].value == 0.0
    scene.set_axes(1)  # lying on x with no mass, it is a line's again
    assert scene.axes == 1
    with pytest.raises(ValueError):
        Scene().set_axes(0)


def test_a_plane_becomes_space_with_every_body_in_z_0_and_back_only_when_all_stay_there():
    from mathematics.core.units_dynamics import KILOGRAM, NEWTON

    scene, ball = launched("45")
    cart = scene.add_body("Cart", x=flat(3, 0), v=flat(1, 0, unit=MS), mass=2.0 * KILOGRAM)
    scene.set_force(cart.id, "push", flat(4, 0, unit=NEWTON))
    scene.set_gravity(flat(0, -9.8, unit=MS2))
    landing = scene.watch_position(ball.id, 0.0 * METRE, axis=1)
    scene.stop_when(landing)

    scene.set_axes(3)  # every vector gains a z of exactly zero
    assert scene.axes == 3
    for body in readings.snapshot(scene)["objects"]:
        for key in ("x", "v", "a"):
            assert body[key]["axes"] == 3
            assert body[key]["components"][2] == {"value": 0.0, "radius": 0.0}
    assert [part.value for part in scene.forces(cart.id)["push"]] == [4.0, 0.0, 0.0]
    assert [part.value for part in scene.gravity] == [0.0, -9.8, 0.0]
    assert scene.run()  # the 45 degree launch lands 40.8 m away, in z = 0 throughout
    [down] = scene.occurrences(landing)
    assert down.validated
    assert abs(scene.reading(ball.id).x[0].value - 40.8163) < 0.05
    assert scene.reading(ball.id).x[2].value == 0.0

    with pytest.raises(ValueError, match="before a run"):
        scene.set_axes(2)
    scene.reset()
    scene.set_axes(2)  # every body lay and moved in z = 0
    assert scene.axes == 2 and readings.snapshot(scene)["objects"][0]["x"]["axes"] == 2

    scene.set_axes(3)
    scene.set_velocity(cart.id, flat(1, 0, 0.5, unit=MS))
    with pytest.raises(ValueError, match="Cart's velocity has z"):
        scene.set_axes(2)  # the cart moves out of the plane
    assert scene.axes == 3
    scene.set_velocity(cart.id, flat(1, 0, 0, unit=MS))
    across = scene.watch_position(cart.id, 0.0 * METRE, axis=2)
    with pytest.raises(ValueError, match="asks along z"):
        scene.set_axes(2)
    scene.unwatch(across)
    scene.set_axes(2)
    assert scene.axes == 2


def test_relative_motion_is_tier_1s_and_a_line_scene_has_none():
    line = Scene()
    car = line.add_object("Car", x=0.0 * METRE, v=decimal("6", MS), a=0.0 * MS2)
    van = line.add_object("Van", x=decimal("10", METRE), v=decimal("4", MS), a=0.0 * MS2)
    with pytest.raises(ValueError):
        readings.relative(line, of=car.id, seen_from=van.id)


def test_every_tier_1_simulation_assumption_names_code_that_cites_it_and_a_test_that_exists():
    ids = [assumption.id for assumption in TIER1_ASSUMPTIONS]
    assert numbered(ids, 1)
    assert not set(ids) & {assumption.id for assumption in TIER0_SIMULATION}
    assert uncited_enforcers(TIER1_ASSUMPTIONS) == []
    assert missing_tests(TIER1_ASSUMPTIONS) == []
    held = {entry["id"]: entry for entry in readings.assumptions_held()}
    assert all(held[i]["tier"] == 1 and held[i]["layer"] == "simulation" for i in ids)
    assert held["A1.2"]["tier"] == 1 and held["A0.22"]["tier"] == 0 and held["A0.1"]["tier"] == 0
