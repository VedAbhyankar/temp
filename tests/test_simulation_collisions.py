"""The simulation at Tier 4: bodies with a size collide.

A body with a mass may be given a radius. A scene that collides bodies, set
before a run to "elastic" or to "stick", checks every pair after each step: a
pair whose centres are no farther apart than their radii's sum while closing
collides there and then, the engine's closed form giving both new velocities;
the calculator starts a new stretch for each from them, and every step is
still checked against it. Each contact is logged with both bodies'
velocities, momenta and kinetic energies before and after, and its verdict:
momentum kept, and kinetic energy kept if elastic. A scene that does not
collide lets bodies pass through each other, as before.

The billiard ball at 2 m/s stops and the struck one leaves at 2 m/s; 2 kg at
3 m/s sticking to 1 kg at rest go on together at 2 m/s, 9 J of kinetic energy
down to 6 J; equal balls meeting off centre leave at right angles; and the
total momentum of an isolated scene never changes.
"""

import pytest

from engine.tier0_kinematics_scalar.quantity import (
    METRE,
    METRE_PER_SECOND,
    SECOND,
    DimensionError,
    agrees,
    decimal,
)
from engine.tier1_vectors.vector import Vector2
from engine.tier1_vectors.vector import agrees as vectors_agree
from engine.tier2_dynamics.units import KILOGRAM
from engine.tier4_momentum.units import NEWTON_SECOND
from registry_checks import missing_tests, numbered, uncited_enforcers
from simulation import readings
from simulation.assumptions import TIER4_ASSUMPTIONS
from simulation.scene import Scene

MS = METRE_PER_SECOND


def at(x, y="0"):
    return Vector2(decimal(x, METRE), decimal(y, METRE))


def moving(x, y="0"):
    return Vector2(decimal(x, MS), decimal(y, MS))


def table(kind="elastic", step="0.0001"):
    scene = Scene(step_size=decimal(step, SECOND), axes=2)
    scene.set_collisions(kind)
    return scene


def ball(scene, name, x, v, mass="0.17", y="0", radius="0.0285"):
    return scene.add_body(
        name, x=at(x, y), v=moving(v), mass=decimal(mass, KILOGRAM), radius=decimal(radius, METRE)
    )


def test_a_billiard_ball_at_2m_per_s_stops_and_the_struck_one_leaves_at_2():
    scene = table()
    cue, target = ball(scene, "Cue ball", "0", "2"), ball(scene, "Object ball", "1", "0")
    scene.stop_at_time(decimal("1", SECOND))
    assert scene.run()

    [collision] = readings.collision_rows(scene)
    assert collision["bodies"] == ["Cue ball", "Object ball"] and collision["kind"] == "elastic"
    assert collision["momentum_kept"] is True and collision["energy_kept"] is True
    assert abs(collision["time"]["value"] - (1 - 0.057) / 2) < 2e-4  # at contact, within a step
    assert vectors_agree(scene.reading(cue.id).v, moving("0"))
    assert vectors_agree(scene.reading(target.id).v, moving("2"))
    for body in (cue, target):  # every step still checked, the calculator following
        assert vectors_agree(scene.reading(body.id).x, scene.reading(body.id).calculator_x)


def test_2kg_at_3m_per_s_sticking_to_1kg_at_rest_go_on_together_at_2_losing_3_of_9_J():
    scene = table("stick")
    heavy = ball(scene, "Heavy", "0", "3", mass="2", radius="0.1")
    light = ball(scene, "Light", "1", "0", mass="1", radius="0.1")
    scene.stop_at_time(decimal("1", SECOND))
    assert scene.run()

    [collision] = readings.collision_rows(scene)
    assert collision["momentum_kept"] is True and collision["energy_kept"] is False
    assert abs(collision["kinetic_before"]["value"] - 9.0) < 1e-9
    assert abs(collision["kinetic_after"]["value"] - 6.0) < 1e-9
    for body in (heavy, light):
        assert vectors_agree(scene.reading(body.id).v, moving("2"))


def test_equal_balls_meeting_off_centre_leave_at_right_angles():
    scene = table()
    cue = ball(scene, "Cue ball", "0", "2")
    target = ball(scene, "Object ball", "0.5", "0", y="0.03")
    scene.stop_at_time(decimal("0.5", SECOND))
    assert scene.run()

    [collision] = readings.collision_rows(scene)
    assert collision["momentum_kept"] and collision["energy_kept"]
    v_cue, v_target = scene.reading(cue.id).v, scene.reading(target.id).v
    assert abs(v_cue.dot(v_target).value) < 1e-9  # perpendicular


def test_an_isolated_scenes_total_momentum_never_changes():
    scene = table()
    ball(scene, "A", "0", "3", mass="1", radius="0.2")
    ball(scene, "B", "1", "-1", mass="2", radius="0.2")
    ball(scene, "C", "2.5", "-2", mass="0.5", radius="0.2")
    start = scene.total_momentum()
    scene.stop_at_time(decimal("3", SECOND))
    scene.run()

    assert len(readings.collision_rows(scene)) >= 2
    assert vectors_agree(scene.total_momentum(), start)
    assert start.dimension == NEWTON_SECOND


def test_a_scene_that_does_not_collide_lets_bodies_pass_through_each_other():
    scene = table(kind=None)
    cue, target = ball(scene, "Cue ball", "0", "2"), ball(scene, "Object ball", "1", "0")
    scene.stop_at_time(decimal("1", SECOND))
    scene.run()
    assert readings.collision_rows(scene) == []
    assert vectors_agree(scene.reading(cue.id).v, moving("2"))


def test_collisions_are_chosen_before_a_run_and_a_radius_is_a_length():
    scene = table()
    with pytest.raises(ValueError):
        scene.set_collisions("bouncy")
    with pytest.raises((DimensionError, TypeError)):
        scene.add_body(
            "Ball",
            x=at("0"),
            v=moving("1"),
            mass=decimal("1", KILOGRAM),
            radius=decimal("1", SECOND),  # a radius is a length
        )
    body = ball(scene, "Ball", "0", "1")
    scene.step()
    with pytest.raises(ValueError):
        scene.set_collisions("stick")
    with pytest.raises(ValueError):
        scene.set_radius(body.id, decimal("1", METRE))


def test_a_collision_starts_the_work_account_over_and_a_snapshot_reads_contacts_and_momentum():
    scene = table()
    cue, target = ball(scene, "Cue ball", "0", "2"), ball(scene, "Object ball", "1", "0")
    scene.stop_at_time(decimal("1", SECOND))
    scene.run()
    account = readings.work_done(scene, target.id)
    assert account["since"]["value"] > 0.4 and account["agrees"] is True
    state = readings.snapshot(scene)
    assert len(state["collisions"]) == 1 and state["total_momentum"]["unit"] == "kg m/s"
    assert state["objects"][1]["radius"]["value"] == 0.0285
    assert agrees(scene.radius(cue.id), decimal("0.0285", METRE))


def test_every_tier_4_simulation_assumption_names_code_that_cites_it_and_a_test_that_exists():
    ids = [assumption.id for assumption in TIER4_ASSUMPTIONS]
    assert numbered(ids, 4)
    assert uncited_enforcers(TIER4_ASSUMPTIONS) == []
    assert missing_tests(TIER4_ASSUMPTIONS) == []
    held = {entry["id"]: entry for entry in readings.assumptions_held()}
    assert all(held[i]["tier"] == 4 and held[i]["layer"] == "simulation" for i in ids)
    assert held["A4.1"]["tier"] == 4


# --- Re-opened at Tier 11c: an instant collision is the limit of a push at sound's speed ----


def test_two_steel_balls_of_25_mm_declare_the_instant_collisions_band_of_4_8_micrometres():
    # Two 25 mm balls of mild steel, one at 1 m/s into the other at rest: each takes a
    # velocity change of 1 m/s. Sound crosses a diameter at the bar speed 5200 +- 50 m/s (CRC
    # Handbook, A9.21) in 4.81 us, and every point keeps within dv L / c_s = 4.81 um of the
    # instant motion (A4.5, A9.14); a ball with no material is flagged rigid by assumption
    scene = table()
    first = ball(scene, "Striker", "0", "1", radius="0.0125")
    second = ball(scene, "Struck", "0.0255", "0", radius="0.0125")
    scene.set_material(first.id, "mild steel")
    scene.stop_at_time(decimal("0.002", SECOND))
    scene.run()
    (hit,) = scene.collisions()
    band = hit.crossings[first.id]["band"]
    assert abs(band.value - 1.0 * 0.025 / 5200.0) < 1e-9
    assert band.lower <= 0.025 / 5150.0 and band.upper >= 0.025 / 5250.0
    assert hit.crossings[second.id] == "rigid by assumption: no speed of sound given (A7.21)"
