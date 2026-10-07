"""The simulation at Tier 7: shapes that touch, resolved after every step.

A floor is a static body: it never moves, lies in a plane and keeps its start. In
contact mode a 0.5 kg ball dropped 0.2 m onto it on the Earth with e = 0.5 rises
to e^2 of its height, 0.05 m, its calculator begun again from the velocity the
floor gave it; its first strike is fresh and carries a proven range, and a strike
after a move by hand is estimated. Two discs meeting off centre keep their
momentum, angular momentum and energy, as the log checks. The laws withdraw
energy where e < 1 and momentum where a static body pushes. A contact whose ranges
cannot place a body fails the step and names why. The lag's acceleration in a
planet's pull holds the pull at every place the step passes.
"""

import pytest

from engine.tier0_kinematics_scalar.quantity import (
    DIMENSIONLESS,
    METRE,
    METRE_PER_SECOND,
    METRE_PER_SECOND_SQUARED,
    SECOND,
    agrees,
    decimal,
)
from engine.tier1_vectors.vector import Vector2
from engine.tier1_vectors.vector import agrees as vectors_agree
from engine.tier2_dynamics.units import KILOGRAM
from engine.tier6_rotation import shapes
from engine.tier6_rotation.units import RADIAN_PER_SECOND
from registry_checks import missing_tests, numbered, uncited_enforcers
from simulation import contacts, readings
from simulation.assumptions import TIER7_ASSUMPTIONS
from simulation.scene import Scene, ValidationError

MS = METRE_PER_SECOND


def place(x, y):
    return Vector2(decimal(x, METRE), decimal(y, METRE))


def velocity(x, y):
    return Vector2(decimal(x, MS), decimal(y, MS))


def floor_scene(e="0.5", dt="0.0005", planet="earth"):
    scene = Scene(step_size=decimal(dt, SECOND), axes=2)
    if planet:
        scene.set_planet(planet)
    scene.set_collisions("contact")
    scene.set_restitution(decimal(e, DIMENSIONLESS))
    floor = scene.add_static_body("Floor", place("0", "-0.5"),
                                  shapes.Box(decimal("4", METRE), decimal("1", METRE)))  # fmt: skip
    return scene, floor


def ball(scene, height="0.3", v="0", name="Ball"):
    return scene.add_rigid_body(name, place("0", height), velocity("0", v), decimal("0.5", KILOGRAM),
                                shapes.Disc(decimal("0.1", METRE)))  # fmt: skip


def test_a_static_floor_never_moves_lies_in_a_plane_and_keeps_its_start():
    scene, floor = floor_scene()
    assert floor.static and floor.mass is None
    with pytest.raises(ValueError, match="A7.8"):
        scene.set_velocity(floor.id, velocity("1", "0"))
    with pytest.raises(ValueError, match="A7.12"):
        scene.schedule_acceleration(floor.id, decimal("1", SECOND),
                                    Vector2(0.0 * METRE_PER_SECOND_SQUARED,
                                            0.0 * METRE_PER_SECOND_SQUARED))  # fmt: skip
    with pytest.raises(ValueError, match="A7.12"):
        scene.set_axes(3)
    with pytest.raises(ValueError, match="A7.12"):
        Scene(axes=3).add_static_body("Floor", Vector2(0.0 * METRE, 0.0 * METRE),
                                      shapes.Box(decimal("1", METRE), decimal("1", METRE)))  # fmt: skip
    for _ in range(10):
        scene.step()
    assert vectors_agree(floor.particle.x, place("0", "-0.5"))
    scene.set_position(floor.id, place("1", "-0.5"))  # moved by hand mid-run
    scene.reset()
    assert vectors_agree(floor.particle.x, place("0", "-0.5"))
    record = readings.snapshot(scene)["objects"][0]
    assert record["static"]["shape"] == "a box 4 m by 1 m" and "mass" not in record
    assert readings.system(scene) is None  # outside the system: it has no mass


def test_contact_is_chosen_before_a_run_and_points_rods_and_dumbbells_pass_through():
    scene, _ = floor_scene(dt="0.001")
    disc = ball(scene, height="0.15")
    point = scene.add_body("Point", place("0.5", "0.15"), velocity("0", "0"),
                           decimal("1", KILOGRAM), radius=decimal("0.1", METRE))  # fmt: skip
    rod = scene.add_rigid_body("Rod", place("-0.5", "0.15"), velocity("0", "0"),
                               decimal("1", KILOGRAM),
                               shapes.Box(decimal("0.5", METRE), 0.0 * METRE))  # fmt: skip
    dumbbell = scene.add_rigid_body("Dumbbell", place("1", "0.15"), velocity("0", "0"),
                                    decimal("1", KILOGRAM),
                                    shapes.Dumbbell(decimal("0.5", METRE)))  # fmt: skip
    assert not contacts.takes_part(scene.get_object(point.id))
    for _ in range(300):
        scene.step()
    with pytest.raises(ValueError, match="before a run"):
        scene.set_collisions(None)
    assert disc.particle.x[1].value > 0.05  # held up by the floor
    for passing in (point, rod, dumbbell):
        assert passing.particle.x[1].value < -0.1  # through the floor, as at the tiers before


def test_restitution_is_checked_chosen_before_a_run_and_a_pair_may_have_its_own():
    scene, floor = floor_scene()
    first = ball(scene)
    with pytest.raises(ValueError, match="A7.6"):
        scene.set_restitution(decimal("1.2", DIMENSIONLESS))
    with pytest.raises(ValueError, match="A7.6"):
        scene.set_pair_restitution(floor.id, first.id, decimal("-0.1", DIMENSIONLESS))
    scene.set_pair_restitution(floor.id, first.id, decimal("0.8", DIMENSIONLESS))
    assert agrees(scene.pair_restitution(first.id, floor.id), decimal("0.8", DIMENSIONLESS))
    rows = readings.snapshot(scene)["pair_restitutions"]
    assert rows[0]["bodies"] == ["Floor", "Ball"] and rows[0]["e"]["value"] == 0.8
    scene.set_pair_restitution(floor.id, first.id, None)
    assert agrees(scene.pair_restitution(floor.id, first.id), decimal("0.5", DIMENSIONLESS))
    scene.step()
    with pytest.raises(ValueError, match="A7.14"):
        scene.set_restitution(decimal("1", DIMENSIONLESS))


def test_a_ball_dropped_on_a_floor_on_the_earth_rises_to_e_squared_of_its_height():
    # Its bottom 0.2 m above the floor; e = 0.5: it rises to e^2 0.2 = 0.05 m. In the
    # Earth's 1/r potential the rise is e^2 h / (1 + (1 - e^2) h / R), 1.2e-8 m below.
    scene, _ = floor_scene(dt="0.0002")
    falling = ball(scene)
    top = scene.watch_velocity(falling.id, 0.0 * MS, axis=1)
    scene.stop_when(top)
    assert scene.run()  # every step checked against the calculator
    [event] = readings.event_rows(scene)
    assert event["validated"] is True
    height = scene.occurrences(top)[0].state_windows[falling.id][0][1] - decimal("0.1", METRE)
    assert agrees(height, decimal("0.05", METRE)) and height.radius < 0.005
    [strike] = scene.contacts()
    assert strike.static_ids == ["obj1"] and strike.moving_ids == [falling.id]
    assert strike.expected == {"momentum": False, "angular momentum": False, "energy": False}


def test_after_a_contact_each_calculator_begins_again_and_a_watch_starts_over():
    scene, _ = floor_scene(dt="0.001")
    falling = ball(scene, height="0.15", v="-2")
    watch = scene.watch_velocity(falling.id, 0.0 * MS, axis=1)
    while not scene.contacts():
        scene.step()
    assert falling.phases[-1].cause == "contact" and falling.spins[-1].cause == "contact"
    assert scene.occurrences(watch) == []  # the strike's jump from -2 to +1 m/s is no crossing
    assert scene.agrees_with_calculator(falling.id)
    assert vectors_agree(falling.phases[-1].v0, falling.particle.v)


def test_a_balls_first_strike_is_fresh_and_a_body_moved_by_hand_is_not():
    scene, _ = floor_scene(e="1", dt="0.001", planet=None)
    falling = ball(scene, height="0.13", v="-4")  # 3 cm above, 4 mm a step
    while not scene.contacts():
        scene.step()
    [first] = scene.contacts()
    assert first.proven, first.reasons
    scene.set_position(falling.id, place("0", "0.099"))  # by hand, 1 mm into the floor
    scene.set_velocity(falling.id, velocity("0", "-1"))
    scene.step()
    second = scene.contacts()[-1]
    assert not second.proven and "the pair may have touched at the step before" in second.reasons


def disc(scene, name, x, y, vx, spin="0"):
    return scene.add_rigid_body(name, place(x, y), velocity(vx, "0"), decimal("1", KILOGRAM),
                                shapes.Disc(decimal("0.1", METRE)),
                                omega=decimal(spin, RADIAN_PER_SECOND))  # fmt: skip


def test_two_discs_meeting_off_centre_keep_the_islands_momentum_angular_momentum_and_energy():
    scene = Scene(step_size=decimal("0.0001", SECOND), axes=2)
    scene.set_collisions("contact")
    moving = disc(scene, "Spinning", "-0.2", "0.05", "2", spin="5")
    resting = disc(scene, "Resting", "0", "-0.05", "0")
    while not scene.contacts():
        scene.step()
    [contact] = scene.contacts()
    assert contact.expected == {"momentum": True, "angular momentum": True, "energy": True}
    assert contact.kept == contact.expected
    assert agrees(moving.particle.omega, decimal("5", RADIAN_PER_SECOND))  # through both centres
    assert agrees(resting.particle.omega, 0.0 * RADIAN_PER_SECOND)
    [row] = readings.contact_rows(scene)
    assert row["bodies"] == ["Spinning", "Resting"] and row["proven"] in (True, False)
    [point] = row["points"]
    assert [push["body"] for push in point["push"]] == ["Resting", "Spinning"]
    assert row["kept"]["energy"] is True and row["pairs"][0]["e"]["value"] == 1.0


def test_the_laws_withdraw_energy_below_e_1_and_momentum_where_a_static_body_pushes():
    scene = Scene(step_size=decimal("0.001", SECOND), axes=2)
    scene.set_collisions("contact")
    disc(scene, "A", "-0.5", "0", "1")
    disc(scene, "B", "0.5", "0", "-1")
    laws = scene.laws()
    assert all(laws[law][0] for law in ("energy", "momentum", "angular momentum"))
    scene.set_restitution(decimal("0.5", DIMENSIONLESS))
    expected, reason = scene.laws()["energy"]
    assert not expected and "e = 0.5" in reason
    scene.add_static_body("Wall", place("2", "0"), shapes.Box(decimal("0.2", METRE),
                                                              decimal("2", METRE)))  # fmt: skip
    laws = scene.laws()
    assert not laws["momentum"][0] and "static body" in laws["momentum"][1]
    assert not laws["angular momentum"][0] and "static body" in laws["angular momentum"][1]


def test_a_contact_whose_ranges_cannot_place_it_fails_the_step_and_says_why():
    scene, _ = floor_scene(dt="0.001", planet=None)
    box = scene.add_rigid_body("Box", place("0", "0.2"), velocity("0", "0"), decimal("1", KILOGRAM),
                               shapes.Box(decimal("0.4", METRE), decimal("0.2", METRE)))  # fmt: skip
    scene.step()
    scene.set_orientation(
        box.id, decimal("0", DIMENSIONLESS).widened_by(decimal("9", DIMENSIONLESS))
    )
    with pytest.raises(ValidationError, match="too wide to place its outline") as refusal:
        scene.step()
    assert readings.assumptions_behind(refusal.value) == ["A7.19"]
    pulled = Scene(step_size=decimal("0.001", SECOND), axes=2)
    pulled.set_collisions("contact")
    pulled.set_gravitation(True)
    disc(pulled, "A", "0", "0", "0")
    disc(pulled, "B", "0.19", "0", "0")
    with pytest.raises(ValidationError, match="gravitation") as refusal:
        pulled.step()
    assert readings.assumptions_behind(refusal.value) == ["A7.19"]


def test_in_a_planets_pull_the_lags_acceleration_holds_the_pull_along_the_step():
    scene, _ = floor_scene(dt="0.01")
    falling = ball(scene, height="10", v="-5")
    obj = scene.get_object(falling.id)
    x0, v0 = obj.particle.x, obj.particle.v
    scene.step()
    a, alpha = contacts._rates(scene, obj, {obj.id: (x0, v0)})
    for place_on_path in (x0, obj.particle.x):
        pull = scene.field_at(place_on_path)
        assert a[1].lower <= pull[1].value <= a[1].upper
    assert a[1].radius > 0.0 and alpha.value == 0.0
    uniform = Scene(step_size=decimal("0.01", SECOND), axes=2)
    uniform.set_gravity(Vector2(0.0 * METRE_PER_SECOND_SQUARED,
                                decimal("-9.8", METRE_PER_SECOND_SQUARED)))  # fmt: skip
    held = ball(uniform)
    uniform.step()
    a, _ = contacts._rates(uniform, uniform.get_object(held.id), {})
    assert a[1].value == -9.8 and a[1].radius < 1e-14  # constant through the step: rounding


def test_every_tier_7_simulation_assumption_names_code_that_cites_it_and_a_test_that_exists():
    ids = [a.id for a in TIER7_ASSUMPTIONS]
    assert numbered(ids, 7) and ids[0] == "A7.12"
    assert uncited_enforcers(TIER7_ASSUMPTIONS) == []
    assert missing_tests(TIER7_ASSUMPTIONS) == []


def test_the_assumptions_held_gather_tier_7s_engine_and_simulation_registries():
    held = {entry["id"]: entry for entry in readings.assumptions_held()}
    for n in range(1, 22):
        entry = held[f"A7.{n}"]
        assert entry["tier"] == 7
        assert entry["layer"] == ("engine" if n <= 11 else "simulation")


def test_a_push_at_one_corner_moves_the_far_corner_in_the_same_step():
    # A7.21: a box tilted 30 degrees strikes the floor at its lowest corner; in the step
    # the contact is found, its highest corner, 0.45 m away, already moves sideways at
    # -omega r_y, as a rigid body's does. A real box would wait for sound to cross it.
    scene, _ = floor_scene(dt="0.0002")
    tilt = decimal("0.5235987755982988", DIMENSIONLESS)  # 30 degrees
    box = scene.add_rigid_body("Box", place("0", "0.2"), velocity("0", "-2"),
                               decimal("2", KILOGRAM),
                               shapes.Box(decimal("0.4", METRE), decimal("0.2", METRE)),
                               orientation=tilt)  # fmt: skip
    while not scene.contacts():
        scene.step()
    [strike] = scene.contacts()
    assert strike.time.value == scene.time.value
    (v0, w0), (v1, w1) = strike.velocities_before[box.id], strike.velocities_after[box.id]
    r_x, r_y = 0.123205, 0.186603  # the highest corner's offset from the centre
    far_before = (v0[0].value - w0.value * r_y, v0[1].value + w0.value * r_x)
    far_after = (v1[0].value - w1.value * r_y, v1[1].value + w1.value * r_x)
    assert far_before[0] == 0.0 and far_after[0] > 2.0  # sideways at once, 0.45 m away
    assert abs(far_after[0] + w1.value * r_y) < 1e-12 and w1.upper < 0.0


def test_a_steel_box_struck_at_its_corner_declares_a_band_counting_its_new_spin():
    # Re-opened at Tier 11c (A7.5): the box of A7.21's test, of mild steel. The blow sets it
    # turning, and its far corner's velocity changes by more than its centre's; the band
    # takes the largest change of any point's velocity, |dv| + |d omega| L, with L the box's
    # diagonal, 0.4472 m, crossed by sound at the bar speed 5200 m/s in 86.0 us (A9.14)
    scene, _ = floor_scene(dt="0.0002")
    tilt = decimal("0.5235987755982988", DIMENSIONLESS)  # 30 degrees
    box = scene.add_rigid_body("Box", place("0", "0.2"), velocity("0", "-2"),
                               decimal("2", KILOGRAM),
                               shapes.Box(decimal("0.4", METRE), decimal("0.2", METRE)),
                               orientation=tilt)  # fmt: skip
    scene.set_material(box.id, "mild steel")
    while not scene.contacts():
        scene.step()
    [strike] = scene.contacts()
    (v0, w0), (v1, w1) = strike.velocities_before[box.id], strike.velocities_after[box.id]
    crossing = strike.crossings[box.id]
    tau = crossing["crossing"].value
    assert abs(tau - 0.2**0.5 / 5200.0) < 1e-9
    centre = (v1 - v0).magnitude().value
    r_x, r_y = 0.123205, 0.186603  # the highest corner's offset from the centre
    corner = ((v1[0].value - w1.value * r_y - v0[0].value + w0.value * r_y) ** 2
              + (v1[1].value + w1.value * r_x - v0[1].value - w0.value * r_x) ** 2) ** 0.5  # fmt: skip
    assert corner > centre  # the spin moves the far corner more than the centre
    assert crossing["band"].lower >= corner * tau  # the band holds the far corner's change
    assert crossing["band"].value > centre * tau
