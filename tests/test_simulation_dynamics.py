"""The simulation at Tier 2: bodies with a mass, moved by forces.

A scene of two or three axes holds, beside Tier 1's bodies whose acceleration
is given, bodies with a mass. Each of these is pushed by its named forces and
pulled by the scene's uniform field, its weight m g; every step the forces are
applied to Tier 2's particle and cleared, and the calculator follows a = F/m
in closed form, a new stretch whenever a force changes. Every step is checked
on every axis and every event proven, as before.

The same 200 N push for 2 s speeds a 20 kg cart to 20 m/s and a 1000 kg car to
0.4 m/s. A 2 kg and a 10 kg ball dropped together from 20 m land together at
2.0203 s. A 1 kg block under 5 N reaches 10 m/s after 2 s. Balanced forces
leave a puck at its velocity. Two skaters pushing apart feel one push, equal
and opposite. A mass is chosen before a run and never changes in it; the field
is the scene's, chosen before a run too; and a body with a mass is never told
its acceleration.
"""

import pytest

from mathematics.core.quantity import (
    METRE,
    METRE_PER_SECOND,
    METRE_PER_SECOND_SQUARED,
    SECOND,
    DimensionError,
    agrees,
    decimal,
    quoted,
)
from mathematics.geometry.vector import AxisCountError, Vector2, Vector3
from mathematics.geometry.vector import agrees as vectors_agree
from physics.dynamics import pairs
from mathematics.core.units_dynamics import KILOGRAM, NEWTON
from physics.rotation import shapes
from registry_checks import missing_tests, numbered, uncited_enforcers
from simulation.mechanics import frames as chosen_frames
from simulation.observables import readings
from simulation.epistemic.assumptions import TIER2_ASSUMPTIONS
from simulation.scene import Scene, ValidationError

MS, MS2 = METRE_PER_SECOND, METRE_PER_SECOND_SQUARED
EARTH = Vector2(0.0 * MS2, decimal("-9.8", MS2))


def plane(step="0.01"):
    return Scene(step_size=decimal(step, SECOND), axes=2)


def at(x="0", y="0"):
    return Vector2(decimal(x, METRE), decimal(y, METRE))


def moving(x="0", y="0"):
    return Vector2(decimal(x, MS), decimal(y, MS))


def newtons(x, y):
    return Vector2(decimal(x, NEWTON), decimal(y, NEWTON))


def kg(text):
    return decimal(text, KILOGRAM)


def test_the_same_200N_push_for_2s_speeds_a_20kg_cart_to_20m_per_s_and_a_1000kg_car_to_0_4():
    scene = plane()
    cart = scene.add_body("Cart", x=at(), v=moving(), mass=kg("20"))
    car = scene.add_body("Car", x=at(y="5"), v=moving(), mass=kg("1000"))
    for body in (cart, car):
        scene.set_force(body.id, "push", newtons("200", "0"))
        scene.schedule_force(body.id, decimal("2", SECOND), "push", None)  # the push ends
    halfway = scene.watch_velocity(cart.id, decimal("10", MS), axis=0)
    scene.stop_at_time(decimal("3", SECOND))
    assert scene.run()

    assert agrees(scene.reading(cart.id).v[0], 20.0 * MS)
    assert agrees(scene.reading(car.id).v[0], decimal("0.4", MS))
    [event] = scene.occurrences(halfway)
    assert event.validated and agrees(event.calculator, 1.0 * SECOND)
    # after the push, nothing: each coasts at its speed
    assert agrees(scene.reading(cart.id).a[0], 0.0 * MS2)


def test_a_2kg_and_a_10kg_ball_dropped_together_from_20m_land_together_at_2_0203s():
    scene = plane("0.001")
    scene.set_gravity(EARTH)
    light = scene.add_body("Light ball", x=at(y="20"), v=moving(), mass=kg("2"))
    heavy = scene.add_body("Heavy ball", x=at("1", "20"), v=moving(), mass=kg("10"))
    landings = [scene.watch_position(b.id, 0.0 * METRE, axis=1) for b in (light, heavy)]
    scene.stop_when(landings[1])
    assert scene.run()

    for watch in landings:
        [event] = scene.occurrences(watch)
        assert event.validated and agrees(event.calculator, quoted("2.0203", SECOND))
    assert (
        scene.occurrences(landings[0])[0].noticed.value
        == scene.occurrences(landings[1])[0].noticed.value
    )
    weight = readings.snapshot(scene)["objects"][1]["weight"]
    assert abs(weight["components"][1]["value"] + 98.0) < 1e-12 and weight["unit"] == "kg m/s^2"


def test_a_1kg_block_under_5N_reaches_10m_per_s_and_10m_after_2s():
    scene = plane()
    block = scene.add_body("Block", x=at(), v=moving(), mass=kg("1"))
    scene.set_force(block.id, "push", newtons("5", "0"))
    scene.stop_at_time(decimal("2", SECOND))
    assert scene.run()
    reading = scene.reading(block.id)

    assert agrees(reading.v[0], 10.0 * MS) and vectors_agree(reading.x, reading.calculator_x)
    assert agrees(reading.calculator_x[0], 10.0 * METRE)
    assert vectors_agree(reading.a, Vector2(decimal("5", MS2), 0.0 * MS2))


def test_balanced_forces_leave_a_puck_at_its_velocity_and_forces_add_as_vectors():
    scene = plane()
    puck = scene.add_body("Puck", x=at(), v=moving("3", "-2"), mass=kg("0.17"))
    scene.set_force(puck.id, "left", newtons("-40", "10"))
    scene.set_force(puck.id, "right", newtons("40", "-10"))
    sled = scene.add_body("Sled", x=at(y="9"), v=moving(), mass=kg("1"))
    scene.set_force(sled.id, "east", newtons("3", "0"))
    scene.set_force(sled.id, "north", newtons("0", "4"))
    scene.stop_at_time(decimal("1", SECOND))
    assert scene.run()

    assert scene.reading(puck.id).v[0].value == 3.0
    assert vectors_agree(scene.reading(puck.id).x, at("3", "-2"))
    sled_reading = scene.reading(sled.id)
    assert vectors_agree(sled_reading.a, Vector2(decimal("3", MS2), decimal("4", MS2)))
    assert agrees(sled_reading.a.magnitude(), decimal("5", MS2))


def test_two_skaters_pushing_apart_feel_one_push_equal_and_opposite():
    scene = plane()
    light = scene.add_body("Light skater", x=at(), v=moving(), mass=kg("50"))
    heavy = scene.add_body("Heavy skater", x=at("1"), v=moving(), mass=kg("100"))
    scene.set_force_pair(heavy.id, light.id, "push", newtons("200", "0"))
    scene.schedule_force_pair(heavy.id, light.id, decimal("0.5", SECOND), "push", None)
    scene.stop_at_time(decimal("2", SECOND))
    assert scene.run()

    assert agrees(scene.reading(light.id).v[0], decimal("-2", MS))
    assert agrees(scene.reading(heavy.id).v[0], decimal("1", MS))
    with pytest.raises(ValueError):
        scene.set_force_pair(light.id, light.id, "push", newtons("1", "0"))  # one body is no pair


def skaters(step="0.01"):
    scene = plane(step)
    light = scene.add_body("Light skater", x=at(), v=moving(), mass=kg("50"))
    heavy = scene.add_body("Heavy skater", x=at("1"), v=moving(), mass=kg("100"))
    scene.set_force_pair(heavy.id, light.id, "push", newtons("200", "0"))
    scene.schedule_force_pair(heavy.id, light.id, decimal("0.5", SECOND), "push", None)
    return scene, light, heavy


def kinds_of(scene):
    return {pair["kind"] for pair in scene.interactions()}


def test_every_interaction_is_a_pair_whose_sum_holds_zero_at_every_step():
    scene, light, heavy = skaters()
    [push] = scene.interactions()
    assert push["ids"] == (heavy.id, light.id) and push["name"] == "push"
    assert pairs.balanced(push["on_first"], push["on_second"])
    scene.stop_at_time(decimal("1", SECOND))
    assert scene.run()  # every step checked; the pair ended together at 0.5 s
    assert scene.interactions() == []

    # A collision's impulses, m (v' - v) each: 0.34 N s and -0.34 N s.
    table = plane("0.0001")
    table.set_collisions("elastic")
    cue = table.add_body("Cue ball", x=at(), v=moving("2"), mass=kg("0.17"),
                         radius=decimal("0.0285", METRE))  # fmt: skip
    table.add_body("Object ball", x=at("0.1"), v=moving(), mass=kg("0.17"),
                   radius=decimal("0.0285", METRE))  # fmt: skip
    while not table.collisions():
        table.step()
    [strike] = [pair for pair in table.interactions() if pair["kind"] == "collision"]
    assert agrees(strike["on_first"][0], decimal("-0.34", NEWTON * SECOND))
    assert pairs.balanced(strike["on_first"], strike["on_second"])
    table.step()
    assert kinds_of(table) == set()  # a collision's pair lasts its instant

    # Gravitation's pulls between two members, taken both ways.
    sky = plane()
    sky.add_body("Star", x=at(), v=moving(), mass=kg("1e30"))
    sky.add_body("Planet", x=at("1e11"), v=moving("0", "3e4"), mass=kg("6e24"))
    sky.set_gravitation(True)
    sky.step()
    [pull] = sky.interactions()
    assert pull["kind"] == "gravitation" and pairs.balanced(pull["on_first"], pull["on_second"])
    # G M m / r^2 = 6.6743e-11 x 1e30 x 6e24 / 1e22 N, toward the planet, within G's range
    assert agrees(pull["on_first"][0], decimal("4.00458e22", NEWTON))

    # A contact point's impulses: + on the ball, its reaction on the floor.
    room = plane("0.001")
    room.set_collisions("contact")
    room.add_static_body("Floor", at("0", "-0.5"), shapes.Box(decimal("4", METRE),
                                                             decimal("1", METRE)))  # fmt: skip
    room.add_rigid_body("Ball", at("0", "0.15"), moving("0", "-2"), kg("0.5"),
                        shapes.Disc(decimal("0.1", METRE)))  # fmt: skip
    while not room.contacts():
        room.step()
    [point] = [pair for pair in room.interactions() if pair["kind"] == "contact"]
    assert point["on_second"][1].value > 0.0  # the floor pushes the ball up
    assert pairs.balanced(point["on_first"], point["on_second"])


def test_a_pair_that_does_not_sum_to_zero_fails_the_step_naming_the_third_law():
    scene, light, heavy = skaters()
    scene.step()
    light.forces["push"] = newtons("-150", "0")  # one end changed behind the scene's back,
    scene._begin_phase(light)  # its calculator told, so that only the pair is wrong
    with pytest.raises(ValidationError, match="Light skater") as failure:
        scene.step()
    assert readings.assumptions_behind(failure.value) == ["A2.18"]
    assert "sum to" in str(failure.value) and "push" in str(failure.value)


def test_a_push_set_as_a_pair_keeps_momentum_and_one_end_is_never_set_alone():
    scene, light, heavy = skaters()
    promised = scene.laws()
    assert promised["momentum"][0] is True
    assert promised["energy"] == (False, "a push between two bodies does work on both")
    assert promised["angular momentum"][0] is False
    with pytest.raises(ValueError, match="A2.18") as refused:
        scene.set_force(light.id, "push", newtons("-100", "0"))
    assert readings.assumptions_behind(refused.value) == ["A2.18"]
    with pytest.raises(ValueError, match="A2.18"):
        scene.schedule_force(heavy.id, decimal("0.2", SECOND), "push", None)
    third = scene.add_body("Third skater", x=at("3"), v=moving(), mass=kg("70"))
    with pytest.raises(ValueError, match="one name, one pair"):
        scene.set_force_pair(third.id, light.id, "push", newtons("10", "0"))
    scene.set_force(third.id, "wind", newtons("1", "0"))  # a force on one body alone
    assert scene.laws()["momentum"][0] is False
    scene.set_force(third.id, "wind", None)
    scene.schedule_force(third.id, decimal("1", SECOND), "wind", None)
    scene.remove_object(third.id)
    scene.stop_at_time(decimal("2", SECOND))
    assert scene.run()
    momentum = {row["law"]: row for row in readings.laws(scene)}["momentum"]
    assert momentum["expected"] is True and momentum["verdict"] == "kept"
    assert scene.pair_partner(light.id, "push") == heavy.id
    assert scene.force_pairs() == [(heavy.id, light.id, "push")]


def test_a_body_with_a_mass_is_never_told_its_acceleration_and_its_mass_is_chosen_before_a_run():
    scene = plane()
    body = scene.add_body("Body", x=at(), v=moving(), mass=kg("2"))
    with pytest.raises(ValueError):
        scene.set_acceleration(body.id, Vector2(decimal("1", MS2), 0.0 * MS2))
    scene.set_mass(body.id, kg("4"))  # at the start: choosing the body
    assert agrees(scene.reading(body.id).mass, kg("4"))
    scene.step()
    with pytest.raises(ValueError):
        scene.set_mass(body.id, kg("5"))  # A2.1: not during a run
    scene.set_gravity(EARTH)  # a field of the environment may be set at any moment (A5.15)
    assert scene.weight(body.id) is not None
    with pytest.raises(ValueError):
        scene.schedule_acceleration(body.id, decimal("1", SECOND), EARTH)


def test_masses_and_forces_are_refused_where_they_do_not_belong():
    line = Scene()
    with pytest.raises(ValueError):
        line.add_body("Body", x=0.0 * METRE, v=0.0 * MS, mass=kg("1"))  # vectors only
    scene = plane()
    with pytest.raises((DimensionError, TypeError)):
        scene.add_body("Body", x=at(), v=moving(), mass=decimal("1", METRE))
    with pytest.raises(ValueError):
        scene.add_body("Body", x=at(), v=moving(), mass=0.0 * KILOGRAM)
    body = scene.add_body("Body", x=at(), v=moving(), mass=kg("1"))
    with pytest.raises(DimensionError):
        scene.set_force(body.id, "push", Vector2(decimal("1", MS2), 0.0 * MS2))
    with pytest.raises(AxisCountError):
        scene.set_force(body.id, "push", Vector3(*(decimal("1", NEWTON) for _ in range(3))))
    with pytest.raises(DimensionError):
        scene.set_gravity(newtons("0", "-9.8"))  # a field is an acceleration, N/kg
    ball = scene.add_object("Ball", x=at(), v=moving(), a=EARTH)
    with pytest.raises(ValueError):
        scene.set_force(ball.id, "push", newtons("1", "0"))  # no mass: a given acceleration


def test_reset_brings_back_the_start_forces_and_a_later_force_lasts_until_reset():
    scene = plane()
    block = scene.add_body("Block", x=at(), v=moving(), mass=kg("1"))
    scene.set_force(block.id, "push", newtons("5", "0"))
    for _ in range(100):
        scene.step()
    scene.set_force(block.id, "push", newtons("-5", "0"))  # mid-run: from now on
    for _ in range(100):
        scene.step()
    assert agrees(scene.reading(block.id).v[0], 0.0 * MS)
    scene.reset()

    assert vectors_agree(scene.reading(block.id).a, Vector2(decimal("5", MS2), 0.0 * MS2))
    assert vectors_agree(scene.forces(block.id)["push"], newtons("5", "0"))


def test_a_snapshot_reads_each_bodys_mass_forces_weight_and_net_force_before_any_step():
    scene = plane()
    scene.set_gravity(EARTH)
    crate = scene.add_body("Crate", x=at(), v=moving(), mass=kg("10"))
    scene.set_force(crate.id, "push", newtons("50", "0"))
    state = readings.snapshot(scene)
    [body] = state["objects"]

    assert body["mass"]["value"] == 10.0 and body["mass"]["unit"] == "kg"
    assert [c["value"] for c in body["forces"]["push"]["components"]] == [50.0, 0.0]
    assert [c["value"] for c in body["weight"]["components"]] == [0.0, -98.0]
    assert [c["value"] for c in body["net_force"]["components"]] == [50.0, -98.0]
    assert [c["value"] for c in body["a"]["components"]] == [5.0, -9.8]
    assert state["gravity"]["unit"] == "m/s^2"
    scene.step()
    telemetry = readings.snapshot(scene)["objects"][0]["telemetry"]
    assert telemetry["mass"]["value"] == 10.0 and "net force" in telemetry


def test_every_tier_2_simulation_assumption_names_code_that_cites_it_and_a_test_that_exists():
    ids = [assumption.id for assumption in TIER2_ASSUMPTIONS]
    assert numbered(ids, 2)
    assert uncited_enforcers(TIER2_ASSUMPTIONS) == []
    assert missing_tests(TIER2_ASSUMPTIONS) == []
    held = {entry["id"]: entry for entry in readings.assumptions_held()}
    assert all(held[i]["tier"] == 2 and held[i]["layer"] == "simulation" for i in ids)
    assert held["A2.1"]["tier"] == 2 and held["A2.3"]["layer"] == "engine"


def test_with_the_third_law_off_a_push_acts_on_the_first_alone_and_momentum_is_not_promised():
    scene, light, heavy = skaters()
    assert scene.third_law is True
    scene.set_third_law(False)  # before a run; the light skater's reaction taken away
    assert scene.third_law is False and readings.snapshot(scene)["third_law"] is False
    assert "push" in scene.forces(heavy.id) and "push" not in scene.forces(light.id)
    expected, reason = scene.laws()["momentum"]
    assert expected is False and reason.startswith("the third law is off")
    scene.set_law_check("momentum", True)
    assert [row["kind"] for row in readings.law_warnings(scene)] == ["setting"]
    scene.stop_at_time(decimal("1", SECOND))
    assert scene.run()  # the scheduled end of the push, its reaction never made
    assert vectors_agree(scene.reading(heavy.id).v, moving("1"))
    assert vectors_agree(scene.reading(light.id).v, moving())  # never pushed back
    total = readings.system(scene)["momentum"]["components"][0]["value"]
    assert total == pytest.approx(100.0)  # 200 N for 0.5 s, on one body alone
    momentum = {row["law"]: row for row in readings.laws(scene)}["momentum"]
    assert momentum["verdict"] == "changes, as the environment allows"
    with pytest.raises(ValueError, match="A2.19") as refused:
        scene.set_third_law(True)
    assert readings.assumptions_behind(refused.value) == ["A2.19"]
    scene.reset()
    scene.set_third_law(True)  # at the start again: the reaction is made once more
    assert vectors_agree(scene.forces(light.id)["push"], newtons("-200", "0"))


def test_with_the_third_law_off_a_reaction_found_fails_the_step():
    scene, light, heavy = skaters()
    scene.set_third_law(False)
    scene.step()
    light.forces["push"] = newtons("-200", "0")  # a reaction made behind the scene's back
    scene._begin_phase(light)
    with pytest.raises(ValidationError, match="the third law is off") as failure:
        scene.step()
    assert readings.assumptions_behind(failure.value) == ["A2.19"]


def falling_elevator():
    scene = plane()
    scene.set_planet("earth")
    elevator = scene.add_body("Elevator", x=at("0", "100"), v=moving(), mass=kg("1000"))
    apple = scene.add_body("Apple", x=at("0", "101.5"), v=moving(), mass=kg("0.2"))
    return scene, elevator, apple


def test_in_a_falling_elevator_the_laws_hold_once_the_frame_force_is_counted():
    scene, elevator, apple = falling_elevator()
    assert scene.frame is None and scene.frame_view() == [] and readings.frame(scene) is None
    scene.set_frame(elevator.id)
    scene.stop_at_time(decimal("0.1", SECOND))
    assert scene.run()  # the verdict checked every step
    lift, fruit = scene.frame_view()
    assert vectors_agree(lift["x"], at()) and all(c.lower <= 0.0 <= c.upper for c in lift["a"])
    assert fruit["holds"] and lift["holds"]
    frame_force = fruit["fictitious"]["frame"]  # -m A: the elevator's weight per kg, turned up
    left = (frame_force + fruit["force"])[1].value  # the tide's force on the apple, m a'
    assert left == pytest.approx(0.2 * 4.624e-6, rel=1e-3)
    assert fruit["a"][1].value == pytest.approx(4.624e-6, rel=1e-3)  # the tide, 2 g h / R
    assert fruit["a"][1].lower > 0.0  # surely upward
    scene.set_fictitious_forces(False)  # uncounted: the laws fail, by -A, for both
    shown = readings.frame(scene)
    assert shown["counted"] is False and not any(row["holds"] for row in shown["bodies"])
    assert shown["bodies"][1]["unexplained"]["components"][1]["value"] == pytest.approx(9.82, 1e-3)
    scene.step()  # uncounted, the step does not fail: the observer chose not to count
    scene.set_frame(None)
    assert scene.frame is None and readings.snapshot(scene)["frame"] is None


def test_an_edit_made_on_the_drawing_from_the_elevator_reaches_the_scene_as_it_was_read():
    """A2.20: x = X + x', v = V + v' and a = A + a' undo the drawing's reading, and a force
    is the same in the scene and in axes that stay parallel to it."""
    scene, elevator, apple = falling_elevator()
    scene.set_frame(elevator.id)
    for _ in range(20):
        scene.step()
    seen, reading = chosen_frames.drawn(scene)[apple.id], scene.reading(apple.id)
    assert seen["x"][1].value == pytest.approx(1.5, abs=1e-5)  # it floats beside the lift
    for role, drawn, held in (("position", "x", reading.x), ("velocity", "v", reading.v),
                              ("acceleration", "a", reading.a)):  # fmt: skip
        back = chosen_frames.in_scene(scene, apple.id, role, seen[drawn])
        assert [c.value for c in back] == pytest.approx([c.value for c in held], abs=1e-9)
    pull = at("3", "4")
    assert chosen_frames.in_scene(scene, apple.id, "force", pull) is pull
    assert chosen_frames.along(scene, pull) is pull


def test_a_frame_force_left_out_of_the_count_fails_the_step(monkeypatch):
    scene, elevator, apple = falling_elevator()
    scene.set_frame(elevator.id)
    scene.step()
    from physics.dynamics import frames as moving_frames

    monkeypatch.setattr(moving_frames, "frame_force", lambda m, a, signs=None: a * 0.0 * m)
    with pytest.raises(ValidationError, match="unexplained") as failure:
        scene.step()
    assert readings.assumptions_behind(failure.value) == ["A2.20"]
