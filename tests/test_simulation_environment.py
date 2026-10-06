"""The scene's environment: space with its metric, and fields with members.

A scene chooses its metric before a run; in taxicab space two discs touch at
the corners of their diamonds. The uniform field and gravitation are fields of
the environment: each acts on the bodies registered to it, and may be turned on
or off at any moment, the calculator starting a new stretch. An orbit in
taxicab space keeps what its formulation promises, and the laws say which: the
potential keeps energy and lets angular momentum change, the force law keeps
angular momentum and lets energy change; in Euclidean space both keep both.
"""

import pytest

from engine.tier0_kinematics_scalar.quantity import (
    METRE,
    METRE_PER_SECOND,
    METRE_PER_SECOND_SQUARED,
    SECOND,
    decimal,
)
from engine.tier1_vectors.vector import Vector2
from engine.tier2_dynamics.units import KILOGRAM
from engine.tier5_gravitation import gravity
from registry_checks import missing_tests, uncited_enforcers
from simulation import readings
from simulation.assumptions import TIER5_ENVIRONMENT_ASSUMPTIONS
from simulation.scene import Scene

MS, MS2 = METRE_PER_SECOND, METRE_PER_SECOND_SQUARED
EARTH = Vector2(0.0 * MS2, decimal("-9.8", MS2))


def at(x, y="0"):
    return Vector2(decimal(x, METRE), decimal(y, METRE))


def still():
    return Vector2(0.0 * MS, 0.0 * MS)


def test_the_metric_is_chosen_before_a_run_and_measures_where_bodies_touch():
    def touching_after(metric):
        scene = Scene(step_size=decimal("0.001", SECOND), axes=2)
        scene.set_metric(metric)
        scene.set_collisions("elastic")
        scene.add_body("A", at("0"), Vector2(decimal("1", MS), decimal("1", MS)),
                       decimal("1", KILOGRAM), radius=decimal("0.5", METRE))  # fmt: skip
        scene.add_body("B", at("1.6", "1.6"), still(), decimal("1", KILOGRAM),
                       radius=decimal("0.5", METRE))  # fmt: skip
        for _ in range(1000):
            scene.step()
        return readings.collision_rows(scene)

    # A moves along the diagonal toward B. Their Euclidean distance, 2.263 m, closes to the
    # 1 m of their radii at t = 0.894 s; their taxicab distance, 3.2 m, closes to 1 m only
    # at t = 1.1 s, after the 1 s run: the same scene, measured by another metric
    [hit] = touching_after("euclidean")
    assert 0.89 < hit["time"]["value"] < 0.9
    assert touching_after("manhattan") == []
    scene = Scene(step_size=decimal("0.01", SECOND), axes=2)
    with pytest.raises(ValueError):
        scene.set_metric("crooked")
    scene.add_body("A", at("0"), still(), decimal("1", KILOGRAM))
    scene.step()
    with pytest.raises(ValueError):
        scene.set_metric("manhattan")  # space is chosen before a run
    assert scene.metric.name == "euclidean"


def test_a_field_acts_on_its_members_alone_and_turns_on_and_off_mid_run():
    scene = Scene(step_size=decimal("0.01", SECOND), axes=2)
    scene.set_gravity(EARTH)
    held = scene.add_body("Held", at("0", "10"), still(), decimal("1", KILOGRAM))
    free = scene.add_body("Free", at("1", "10"), still(), decimal("1", KILOGRAM))
    assert scene.members("uniform field") == [held.id, free.id]
    scene.unregister("uniform field", free.id)
    for _ in range(100):
        scene.step()
    assert scene.reading(free.id).v[1].value == 0.0  # no field acts on it
    assert abs(scene.reading(held.id).v[1].value + 9.8) < 1e-9
    scene.set_field_on("uniform field", False)  # off mid-run: the held body coasts
    for _ in range(100):
        scene.step()  # every step still checked against the calculator's new stretch
    assert abs(scene.reading(held.id).v[1].value + 9.8) < 1e-9
    assert scene.gravity is None and scene.weight(held.id) is None
    env = readings.environment(scene)
    assert env["metric"] == "euclidean" and env["fields"][0]["on"] is False


def orbit(metric, formulation):
    scene = Scene(step_size=decimal("0.005", SECOND), axes=2)
    scene.set_metric(metric)
    scene.set_integrator("velocity verlet")
    scene.set_gravitation(True)
    scene.set_formulation("gravitation", formulation)
    big, small = decimal("1e12", KILOGRAM), decimal("1", KILOGRAM)
    speed = gravity.circular_speed(big, decimal("10", METRE))
    scene.add_body("Planet", at("0"), still(), big)
    scene.add_body("Moon", at("6", "8"), Vector2(speed * -0.8, speed * 0.6), small)
    for _ in range(1500):
        scene.step()
    return {row["law"]: row for row in readings.laws(scene)}


def test_in_taxicab_space_each_formulation_keeps_what_it_promises_and_the_laws_say_so():
    laws = orbit("manhattan", "potential")
    assert laws["energy"]["verdict"] == "kept"
    assert laws["angular momentum"]["verdict"] == "changes, as the environment allows"
    laws = orbit("manhattan", "force")
    assert laws["angular momentum"]["verdict"] == "kept"
    assert laws["energy"]["verdict"] == "changes, as the environment allows"
    laws = orbit("euclidean", "potential")
    assert all(row["verdict"] == "kept" for row in laws.values())
    assert not any(row["verdict"] == "BROKEN" for row in laws.values())


def test_a_taxicab_potential_on_an_axis_is_flagged_and_the_step_refused():
    # A moon on the x axis: its separation from the planet has no y component, where the
    # taxicab distance |dx| + |dy| has a kink and its gradient no value
    from simulation.scene import ValidationError

    scene = Scene(step_size=decimal("0.01", SECOND), axes=2)
    scene.set_metric("manhattan")
    scene.set_gravitation(True)
    scene.set_formulation("gravitation", "potential")
    planet = scene.add_body("Planet", at("0"), still(), decimal("1e12", KILOGRAM))
    moon = scene.add_body("Moon", at("10"), Vector2(0.0 * MS, decimal("2.5", MS)),
                          decimal("1", KILOGRAM))  # fmt: skip
    assert scene.pulls(moon.id) == {} and planet.id in scene.undefined_pulls(moon.id)
    body = readings.snapshot(scene)["objects"][1]
    assert "slope" in body["undefined_pulls"]["Planet"]
    with pytest.raises(ValidationError):
        scene.step()
    scene.set_formulation("gravitation", "force")  # the force law is defined there
    scene.step()


def test_every_environment_assumption_names_code_that_cites_it_and_a_test_that_exists():
    assert [a.id for a in TIER5_ENVIRONMENT_ASSUMPTIONS] == ["A5.14", "A5.15", "A5.16", "A5.17"]
    assert uncited_enforcers(TIER5_ENVIRONMENT_ASSUMPTIONS) == []
    assert missing_tests(TIER5_ENVIRONMENT_ASSUMPTIONS) == []
