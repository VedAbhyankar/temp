"""Tier 13b in the scene: Einstein's mechanics chosen before a run, each body's clock, flashes,
collisions that keep the 4-momentum, events in any frame, and Newton's model error."""

import pytest

from mathematics.core.quantity import (
    DIMENSIONLESS,
    METRE,
    METRE_PER_SECOND,
    SECOND,
    agrees,
    decimal,
)
from mathematics.geometry.vector import Vector2
from mathematics.core.units_dynamics import KILOGRAM, NEWTON
from mathematics.geometry.spacetime import C
from simulation.observables import readings
from simulation.spacetime import relativity
from simulation.scene import Scene

ZERO = 0.0 * METRE
STILL = Vector2(0.0 * METRE_PER_SECOND, 0.0 * METRE_PER_SECOND)
ELECTRON = decimal("9.1093837015e-31", KILOGRAM)
PUSH = Vector2(decimal("1.602176634e-13", NEWTON), 0.0 * NEWTON)  # e times 1 MV/m


def along(fraction):
    return Vector2(decimal(fraction, DIMENSIONLESS) * C, 0.0 * METRE_PER_SECOND)


def electron_scene(relativistic):
    scene = Scene(axes=2)
    scene.set_step_size(decimal("1e-11", SECOND))
    if relativistic:
        scene.set_relativity(True)
    body = scene.add_body("Electron", Vector2(ZERO, ZERO), STILL, ELECTRON)
    scene.set_force(body.id, "e E", PUSH)
    return scene, body


def test_an_electron_through_a_megavolt_in_a_relativistic_scene_stays_below_c_and_validates():
    scene, body = electron_scene(True)
    reach = scene.watch_position(body.id, decimal("1", METRE), axis=0)
    scene.stop_when(reach)
    scene.run()
    assert (body.particle.v.magnitude() / C).upper < 1.0
    assert all(o.validated for o in scene.occurrences())
    assert scene.proper_time(body.id).upper < scene.time.lower  # its clock lags


def test_newtons_electron_is_flagged_outside_his_domain_at_four_and_a_half_hundredths_of_c():
    scene, body = electron_scene(False)
    for _ in range(20):
        scene.step()
    (row,) = readings.newtonian_domain(scene)
    moment, u = row["flagged"]
    assert 0.0447 < (u[0] / C).value < 0.0447 + 0.0060  # the first step past γ - 1 = 10^-3


def test_a_muon_clock_watch_fires_at_gamma_times_its_mean_life():
    scene = Scene(axes=2)
    scene.set_step_size(decimal("1e-7", SECOND))
    scene.set_relativity(True)
    muon = scene.add_body("Muon", Vector2(ZERO, ZERO), along("0.9994"),
                          decimal("1.883531627e-28", KILOGRAM))  # fmt: skip
    life = decimal("2.1969803e-6", SECOND)
    scene.set_lifetime(muon.id, life)
    watch = scene.watch_proper_time(muon.id, life)
    scene.stop_when(watch)
    scene.run()
    (moment,) = scene.calculator_moments(watch)
    assert abs(moment[0].value / life.value - 28.8718) < 1e-3
    assert abs(scene.survival(muon.id).value - 0.3679) < 0.01


def test_two_balls_at_six_tenths_of_c_stick_into_two_and_a_half_kilograms_and_keep_energy():
    scene = Scene(axes=2)
    scene.set_step_size(decimal("1e-10", SECOND))
    scene.set_relativity(True)
    scene.set_collisions("stick")
    one = decimal("1", KILOGRAM)
    a = scene.add_body("Left", Vector2(decimal("-1", METRE), ZERO), along("0.6"), one,
                       radius=decimal("0.1", METRE))  # fmt: skip
    b = scene.add_body("Right", Vector2(decimal("1", METRE), ZERO), along("-0.6"), one,
                       radius=decimal("0.1", METRE))  # fmt: skip
    for _ in range(60):
        scene.step()
    assert agrees(a.mass + b.mass, decimal("2.5", KILOGRAM))
    assert scene.laws()["energy"][0]
    assert not scene.law_breaks()


def test_a_flash_runs_at_c_and_a_simultaneous_pair_on_a_train_is_ordered_by_the_frame():
    scene = Scene(axes=2)
    scene.set_relativity(True)
    east = Vector2(decimal("1", DIMENSIONLESS), decimal("0", DIMENSIONLESS))
    flash = scene.add_flash("Flash", Vector2(ZERO, ZERO), east, decimal("1", METRE * NEWTON))
    scene.step()
    assert agrees(flash.particle.x[0], C * scene.step_size)
    scene.add_event("rear lit", decimal("0.250173e-6", SECOND), Vector2(decimal("75", METRE), ZERO))
    scene.add_event(
        "rider reaches the front",
        decimal("1.000692e-6", SECOND),
        Vector2(decimal("150", METRE), ZERO),
    )
    assert scene.order("rear lit", "rider reaches the front")[1] == "timelike"
    scene.add_event("far", decimal("0", SECOND), Vector2(decimal("1e9", METRE), ZERO))
    assert scene.order("rear lit", "far")[0] == "depends on the frame"


def test_relativity_is_chosen_before_a_run_and_takes_a_planets_weak_field():
    scene = Scene(axes=2)
    scene.set_planet("earth")
    scene.set_relativity(True)  # A13.16 as Tier 15a re-opens it (item 112): the weak field holds
    assert scene.planet_refusal("earth") is None
    scene = Scene(axes=2)
    scene.step()
    with pytest.raises(ValueError):  # A13.19
        scene.set_relativity(True)


def test_a_slower_light_makes_a_cyclist_shorter_and_her_watch_slow():
    """MR_TOMPKINS_TOWN: c = 10 m/s; a cyclist at 5 m/s has γ = 1.1547, is 13.4% shorter, and
    her watch reads 8.66 s after 10 s of the town's; a rider at 1 m/s^2 by her accelerometer
    never reaches 10 m/s."""
    scene = Scene(axes=2)
    scene.set_step_size(decimal("0.01", SECOND))
    scene.set_relativity(True)
    scene.set_speed_of_light(decimal("10", METRE_PER_SECOND))
    level = Vector2(0.0 * METRE / SECOND**2, 0.0 * METRE / SECOND**2)
    cyclist = scene.add_object("Cyclist", Vector2(ZERO, ZERO),
                               Vector2(decimal("5", METRE_PER_SECOND), 0.0 * METRE_PER_SECOND),
                               level)  # fmt: skip
    rider = scene.add_object("Rider", Vector2(ZERO, ZERO), STILL,
                             Vector2(decimal("1", METRE / SECOND**2), 0.0 * METRE / SECOND**2))  # fmt: skip
    for _ in range(1000):
        scene.step()
    assert abs(scene.proper_time(cyclist.id).value - 8.660254) < 1e-6
    assert abs(1.0 - 1.0 / cyclist.particle.gamma.value - 0.133975) < 1e-6
    assert rider.particle.v[0].upper < 10.0
    with pytest.raises(relativity.RelativityError):  # A13.25
        Scene(axes=2).set_speed_of_light(0.0 * METRE_PER_SECOND)


def test_the_simulations_tier_13b_assumptions_cite_their_code_and_name_their_tests():
    from registry_checks import missing_tests, numbered, uncited_enforcers

    from simulation.epistemic.assumptions import TIER13B_ASSUMPTIONS

    assert uncited_enforcers(TIER13B_ASSUMPTIONS) == []
    assert missing_tests(TIER13B_ASSUMPTIONS) == []
    assert numbered([a.id for a in TIER13B_ASSUMPTIONS], "13")
