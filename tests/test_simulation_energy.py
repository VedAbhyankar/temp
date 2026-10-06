"""The simulation at Tier 3: energy and work, read from a scene's own run.

A body with a mass has a kinetic energy, and in the scene's field a potential
energy, zero at the scene's origin; the two add to its mechanical energy. The
readings work them out with Tier 3's functions from the scene's recorded
states, after the steps, and the scene never consults them. The work each
named force and the weight do is counted stretch by stretch, F . d over each
stretch in which the force is constant, d the body's own simulated
displacement; a body moved by hand jumps without a displacement, and a
velocity changed by hand starts the account over.

A 2 kg ball dropped from 20 m keeps 392 J within its declared range at every
step, while the energy's nominal value climbs by Euler's 1/2 m g^2 t dt. A 1 kg
block pushed by 5 N for 2 s has 50 J of work done on it and gains 50 J. A model
rocket's thrust and weight together do the work its kinetic energy shows.
"""

import pytest

from engine.tier0_kinematics_scalar.quantity import (
    METRE,
    METRE_PER_SECOND,
    METRE_PER_SECOND_SQUARED,
    SECOND,
    agrees,
    decimal,
)
from engine.tier1_vectors.vector import Vector2
from engine.tier2_dynamics.units import KILOGRAM, NEWTON
from engine.tier3_energy.units import JOULE
from registry_checks import missing_tests, uncited_enforcers
from simulation import readings
from simulation.assumptions import TIER3_ASSUMPTIONS
from simulation.scene import Scene

MS, MS2 = METRE_PER_SECOND, METRE_PER_SECOND_SQUARED
EARTH = Vector2(0.0 * MS2, decimal("-9.8", MS2))


def plane(step="0.01"):
    return Scene(step_size=decimal(step, SECOND), axes=2)


def at(x="0", y="0"):
    return Vector2(decimal(x, METRE), decimal(y, METRE))


def still():
    return Vector2(0.0 * MS, 0.0 * MS)


def newtons(x, y):
    return Vector2(decimal(x, NEWTON), decimal(y, NEWTON))


def quantity(fig, dimension):
    from engine.tier0_kinematics_scalar.quantity import Quantity

    return Quantity(fig["value"], dimension, fig["radius"])


def test_a_2kg_ball_dropped_from_20m_keeps_392J_in_range_while_its_nominal_energy_climbs():
    scene = plane()
    scene.set_gravity(EARTH)
    ball = scene.add_body("Ball", x=at(y="20"), v=still(), mass=decimal("2", KILOGRAM))
    start = readings.energy(scene, ball.id)
    assert agrees(quantity(start["mechanical"], JOULE), decimal("392", JOULE))
    for _ in range(200):
        scene.step()
        now = readings.energy(scene, ball.id)
        assert agrees(quantity(now["mechanical"], JOULE), decimal("392", JOULE))
    history = readings.energy_history(scene, ball.id)

    assert len(history) == 201 and history[0]["time"] == 0.0
    drift = history[-1]["mechanical"]["value"] - history[0]["mechanical"]["value"]
    assert abs(drift - 0.5 * 2 * 9.8**2 * 2.0 * 0.01) < 1e-9  # 1.9208 J, Euler's
    assert (
        history[-1]["kinetic"]["value"] > 0.0 and history[-1]["potential"]["unit"] == "kg m^2/s^2"
    )


def test_a_1kg_block_pushed_by_5N_for_2s_has_50J_of_work_done_on_it_and_gains_50J():
    scene = plane()
    block = scene.add_body("Block", x=at(), v=still(), mass=decimal("1", KILOGRAM))
    scene.set_force(block.id, "push", newtons("5", "0"))
    scene.stop_at_time(decimal("2", SECOND))
    assert scene.run()
    account = readings.work_done(scene, block.id)

    assert agrees(quantity(account["by_force"]["push"], JOULE), 50.0 * JOULE)
    assert agrees(quantity(account["kinetic_change"], JOULE), 50.0 * JOULE)
    assert account["agrees"] is True and account["by_weight"] is None
    assert agrees(quantity(account["total"], JOULE), quantity(account["kinetic_change"], JOULE))


def test_a_model_rockets_thrust_and_weight_together_do_the_work_its_kinetic_energy_shows():
    scene = plane()
    scene.set_gravity(EARTH)
    rocket = scene.add_body("Rocket", x=at(), v=still(), mass=decimal("2", KILOGRAM))
    scene.set_force(rocket.id, "thrust", newtons("0", "50"))
    scene.schedule_force(rocket.id, decimal("2", SECOND), "thrust", None)
    scene.stop_at_time(decimal("4", SECOND))
    assert scene.run()
    account = readings.work_done(scene, rocket.id)

    thrust = quantity(account["by_force"]["thrust"], JOULE)
    weight = quantity(account["by_weight"], JOULE)
    assert agrees(thrust, decimal("1520", JOULE))  # 50 N over the 30.4 m of the burn
    assert weight.value < 0.0  # the weight takes energy away as the rocket climbs
    assert account["agrees"] is True


def test_a_jump_by_hand_does_no_work_and_a_velocity_set_by_hand_starts_the_account_over():
    scene = plane()
    block = scene.add_body("Block", x=at(), v=still(), mass=decimal("1", KILOGRAM))
    scene.set_force(block.id, "push", newtons("5", "0"))
    for _ in range(100):
        scene.step()
    scene.set_position(block.id, at("100"))  # lifted and put down 100 m on: no work
    for _ in range(100):
        scene.step()
    account = readings.work_done(scene, block.id)
    assert agrees(quantity(account["by_force"]["push"], JOULE), 50.0 * JOULE)
    assert account["agrees"] is True

    scene.set_velocity(block.id, still())  # stopped by hand: its 50 J taken, by no force
    for _ in range(100):
        scene.step()
    account = readings.work_done(scene, block.id)
    assert agrees(quantity(account["since"], SECOND), 2.0 * SECOND)
    assert agrees(quantity(account["by_force"]["push"], JOULE), 12.5 * JOULE)  # 5 N over 2.5 m
    assert account["agrees"] is True


def test_the_power_of_each_force_is_force_dot_velocity_now():
    scene = plane()
    scene.set_gravity(EARTH)
    rocket = scene.add_body("Rocket", x=at(), v=still(), mass=decimal("2", KILOGRAM))
    scene.set_force(rocket.id, "thrust", newtons("0", "50"))
    for _ in range(100):  # 1 s: 15.2 m/s up
        scene.step()
    rates = readings.power(scene, rocket.id)
    watt = JOULE / SECOND

    assert agrees(quantity(rates["thrust"], watt), decimal("760", watt))  # 50 N x 15.2 m/s
    assert agrees(quantity(rates["weight"], watt), decimal("-297.92", watt))  # -19.6 N x 15.2
    assert agrees(quantity(rates["net"], watt), decimal("462.08", watt))
    marker = scene.add_object("Marker", x=at(), v=still(), a=Vector2(0.0 * MS2, 0.0 * MS2))
    assert readings.power(scene, marker.id) is None


def test_reading_the_energy_changes_nothing_in_the_run():
    def run(read):
        scene = plane()
        scene.set_gravity(EARTH)
        ball = scene.add_body("Ball", x=at(y="20"), v=still(), mass=decimal("2", KILOGRAM))
        for _ in range(150):
            scene.step()
            if read:
                readings.energy(scene, ball.id)
                readings.work_done(scene, ball.id)
                readings.power(scene, ball.id)
        trace = scene.trace(ball.id)
        return list(trace.column("x", 1)), list(trace.radii("x", 1))

    assert run(read=True) == run(read=False)


def test_a_body_without_a_mass_has_no_energy_and_a_snapshot_reads_each_bodys():
    scene = plane()
    scene.set_gravity(EARTH)
    ball = scene.add_body("Ball", x=at(y="10"), v=still(), mass=decimal("2", KILOGRAM))
    marker = scene.add_object("Marker", x=at(), v=still(), a=Vector2(0.0 * MS2, 0.0 * MS2))
    assert readings.energy(scene, marker.id) is None
    with pytest.raises(ValueError):
        readings.work_done(scene, marker.id)
    body = readings.snapshot(scene)["objects"][0]

    assert body["energy"]["potential"]["value"] == pytest.approx(196.0)
    assert body["energy"]["kinetic"]["value"] == 0.0
    assert "energy" not in readings.snapshot(scene)["objects"][1]
    scene.step()
    assert "kinetic energy" in readings.snapshot(scene)["objects"][0]["telemetry"]


def test_every_tier_3_simulation_assumption_names_code_that_cites_it_and_a_test_that_exists():
    ids = [assumption.id for assumption in TIER3_ASSUMPTIONS]
    assert ids == [f"S3.{n}" for n in range(1, len(ids) + 1)]
    assert uncited_enforcers(TIER3_ASSUMPTIONS) == []
    assert missing_tests(TIER3_ASSUMPTIONS) == []
    held = {entry["id"]: entry for entry in readings.assumptions_held()}
    assert all(held[i]["tier"] == 3 and held[i]["layer"] == "simulation" for i in ids)
    assert held["T3.2"]["tier"] == 3 and held["T3.2"]["layer"] == "engine"
