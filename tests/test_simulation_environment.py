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
    assert "has a curl where a member is" in laws["energy"]["reason"]  # computed (A5.19)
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
    assert [a.id for a in TIER5_ENVIRONMENT_ASSUMPTIONS] == [
        "A5.14", "A5.15", "A5.16", "A5.17", "A5.22", "A5.26", "A5.27", "A5.28", "A5.30", "A5.31",
        "A5.44", "A5.51",  # A5.51: 927fc9d3 (the capture), renumbered by 2c9c9fdc
    ]  # fmt: skip
    assert uncited_enforcers(TIER5_ENVIRONMENT_ASSUMPTIONS) == []
    assert missing_tests(TIER5_ENVIRONMENT_ASSUMPTIONS) == []


def test_a_field_scheduled_off_lets_the_ball_coast_and_a_reset_turns_it_back_on():
    scene = Scene(step_size=decimal("0.01", SECOND), axes=2)
    scene.set_gravity(EARTH)
    ball = scene.add_body("Ball", at("0"), Vector2(decimal("5", MS), decimal("9.8", MS)),
                          decimal("1", KILOGRAM))  # fmt: skip
    change = scene.schedule_field("uniform field", decimal("0.5", SECOND), False)
    for _ in range(100):
        scene.step()
    # off at 0.5 s, moving at (5, 9.8 - 4.9) m/s; at 1 s it is 2.45 m further up and 2.5 along
    assert not scene.field("uniform field")["on"] and scene.applied(change)
    x = scene.reading(ball.id).x
    assert abs(x[0].value - 5.0) < 1e-9 and abs(x[1].value - (3.675 + 2.45)) < 0.05
    # the laws are checked from the moment the environment changed, and all three hold
    assert readings.system(scene)["since_reason"] == "the environment changed"
    assert all(row["verdict"] == "kept" for row in readings.laws(scene))
    scene.reset()
    assert scene.field("uniform field")["on"] and not scene.applied(change)


def test_a_law_broken_at_one_step_stays_broken_though_its_total_comes_back():
    # A taxicab potential turns the moon's angular momentum at once; over the run it swings
    # between about 21 and 35 kg m^2/s and passes back through its start, 25.8, more than once
    scene = Scene(step_size=decimal("0.005", SECOND), axes=2)
    scene.set_metric("manhattan")
    scene.set_integrator("velocity verlet")
    scene.set_gravitation(True)
    scene.set_formulation("gravitation", "potential")
    scene.add_body("Planet", at("0"), still(), decimal("1e12", KILOGRAM))
    scene.add_body("Moon", at("6", "8"), Vector2(decimal("-2.06677", MS), decimal("1.55008", MS)),
                   decimal("1", KILOGRAM))  # fmt: skip
    scene.step()
    breaks = scene.law_breaks()
    assert (
        set(breaks) == {"angular momentum"}
        and abs(breaks["angular momentum"].value - 0.005) < 1e-12
    )
    [row] = [r for r in readings.laws(scene) if r["law"] == "angular momentum"]
    assert row["kept"] is False and row["verdict"] == "changes, as the environment allows"


def test_a_watched_law_warns_of_a_setting_that_does_not_promise_it_and_of_the_step_that_breaks_it():
    scene = Scene(step_size=decimal("0.001", SECOND), axes=2)
    scene.add_body(
        "Ball", at("0", "20"), Vector2(decimal("3", MS), 0.0 * MS), decimal("1", KILOGRAM)
    )
    assert readings.law_warnings(scene) == []  # nothing watched
    scene.set_law_check("momentum", True)
    assert readings.law_warnings(scene) == []  # nothing acts: momentum is promised and kept
    scene.set_gravity(EARTH)  # the field pulls from outside: momentum is no longer promised
    [setting] = readings.law_warnings(scene)
    assert setting["kind"] == "setting" and "outside" in setting["reason"]
    scene.step()
    setting, run = readings.law_warnings(scene)
    assert run["kind"] == "run" and run["moment"]["value"] == 0.001 and run["promised"] is False
    scene.set_law_check("momentum", False)
    assert readings.law_warnings(scene) == [] and scene.law_checks() == []
    with pytest.raises(ValueError):
        scene.set_law_check("charge", True)
    # bodies that stick when they meet promise neither energy nor angular momentum
    sticky = Scene(axes=2)
    sticky.set_collisions("stick")
    for x in ("0", "5"):
        sticky.add_body(x, at(x), still(), decimal("1", KILOGRAM), radius=decimal("1", METRE))
    promised = sticky.laws()
    assert promised["momentum"][0] and not promised["energy"][0]
    assert not promised["angular momentum"][0]


def test_a_ball_on_the_earth_falls_in_its_real_pull_and_the_closed_form_holds_it_within_its_bound():
    # dropped from 20 m, thrown level at 3 m/s, in the Earth's real pull: 9.82022 m/s^2 at the
    # ground and falling with height; it lands at t = sqrt(2 h / g) = 2.01823 s, not 9.8's 2.0203
    for method, step in (("explicit euler", "0.001"), ("velocity verlet", "0.01")):
        scene = Scene(step_size=decimal(step, SECOND), axes=2)
        scene.set_integrator(method)
        scene.set_planet("earth")
        ball = scene.add_body("Ball", at("0", "20"), Vector2(decimal("3", MS), 0.0 * MS),
                              decimal("1", KILOGRAM))  # fmt: skip
        assert scene.planet == "earth" and not scene.pulled(ball.id)  # a closed form follows it
        scene.stop_when(scene.watch_position(ball.id, 0.0 * METRE, axis=1))
        assert scene.run()
        [event] = readings.event_rows(scene)
        assert event["validated"] is True
        assert abs(event["calculator"]["value"] - 2.01823) < 1e-5
        # the closed form's model error, from the pull's variation over 20 m, is micrometres
        dx, dv = ball.phases[-1].model
        assert 1e-6 < dx[1].upper < 1e-4 and 1e-6 < dv[1].upper < 1e-3
        laws = {row["law"]: row["verdict"] for row in readings.laws(scene)}
        assert laws["energy"] == "kept"
    # its potential energy is m phi, zero at the ground: 196.40 J at 20 m
    still_ball = Scene(axes=2)
    still_ball.set_planet("earth")
    held = still_ball.add_body("Held", at("0", "20"), still(), decimal("1", KILOGRAM))
    assert abs(still_ball.field_potential(held.id).value - 196.404) < 1e-3
    still_ball.set_planet(None)
    assert still_ball.planet is None and still_ball.field_potential(held.id) is None
    with pytest.raises(ValueError):
        Scene(axes=1).set_planet("earth")


def test_the_planet_does_not_turn_and_what_its_turning_would_add_is_bounded():
    # the Earth turns at 7.292115e-5 rad/s, and the scene leaves it out: a ball 20 m up moving at
    # (3, 4) m/s would gain at most Omega^2 (R + 20 m) = 0.0338779 m/s^2 of centrifugal pull and
    # 2 Omega |v| = 2 x 7.292115e-5 x 5 = 7.29212e-4 m/s^2 of Coriolis pull: 0.0346071 m/s^2
    scene = Scene(axes=2)
    scene.set_planet("earth")
    ball = scene.add_body("Ball", at("0", "20"), Vector2(decimal("3", MS), decimal("4", MS)),
                          decimal("1", KILOGRAM))  # fmt: skip
    bound = scene.turning_left_out(ball.id)
    assert abs(bound.value - 0.0346071) < 1e-6 and bound.radius == 0.0
    # left out of the model: the pull on the ball is the fixed sphere's alone, straight down
    assert scene.reading(ball.id).a[0].value == 0.0
    assert readings.snapshot(scene)["objects"][0]["turning_left_out"]["value"] == bound.value
    # the Moon turns once a sidereal month: Omega^2 R = 1.23089e-5 m/s^2 at its ground, at rest
    scene.set_planet("moon")
    scene.set_velocity(ball.id, still())
    assert abs(scene.turning_left_out(ball.id).value - 1.23090e-5) < 1e-9
    # a body the planet's pull does not act on has nothing left out of it
    scene.unregister("planet", ball.id)
    assert scene.turning_left_out(ball.id) is None


def test_the_world_takes_the_planets_g_m_and_a_named_force_as_its_inputs():
    # A5.26: the scene's law names the numbers its accelerations are made of, the
    # Earth's G M (6 parts in a billion at 3 sigma) and a push measured to 2 %, and
    # takes the World's stand-in for each: G M doubled doubles the pull. Stepped, the
    # World seeds both and carries their ranges into the ball's.
    from engine.tier2_dynamics.units import NEWTON
    from engine.tier0_kinematics_scalar.quantity import Quantity
    from engine.tier5_gravitation.units import EARTH_GM

    scene = Scene(step_size=decimal("0.01", SECOND), axes=2)
    scene.set_integrator("velocity verlet")
    scene.set_planet("earth")
    ball = scene.add_body("Ball", at("0", "20"), Vector2(decimal("3", MS), 0.0 * MS),
                          decimal("1", KILOGRAM))  # fmt: skip
    push = Vector2(Quantity(0.5, NEWTON, 0.01), 0.0 * NEWTON)
    scene.set_force(ball.id, "push", push)
    world = scene.world()
    named = [id(number) for number in world.law.parameters()]
    assert id(EARTH_GM) in named and id(push[0]) in named
    masses, places = world.masses(), [b.x.nominal() for b in world.bodies]
    [pull] = world.law.accelerations(masses, places)
    [doubled] = world.law.accelerations(masses, places, {id(EARTH_GM): EARTH_GM * 2.0})
    assert abs(doubled[1].value - 2.0 * pull[1].value) < 1e-12 and abs(pull[1].value) > 9.8
    assert abs(doubled[0].value - pull[0].value) < 1e-12  # the push stays as it is
    for _ in range(10):
        scene.step()
    seeded = {key for key, _ in scene.world().sensitivity.inputs}
    assert {id(EARTH_GM), id(push[0])} <= seeded
    # the push's range, 0.01 m/s^2 on 1 kg, for 0.1 s: 0.001 m/s on the velocity across
    assert scene.reading(ball.id).v[0].radius > 0.00099
