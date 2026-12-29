"""The simulation at Tier 5: an integrator chosen, and bodies that pull each other.

A scene chooses, before a run, the integrator its bodies with a mass are
stepped by: explicit Euler, Tier 0's and the default; symplectic Euler; or
velocity Verlet. Where the forces are the same wherever the bodies are, the
calculator still follows in closed form and every step is checked: a ball
falling 100 s under Verlet keeps its energy to a millionth and passes every
check. A scene may also, before a run, have its bodies with a mass pull one
another by gravitation. Their motion then has no closed form: they are not
checked against a calculator, their events are undetermined, and their ranges
are the World's estimates. The whole system's momentum and mechanical energy,
kinetic plus the field's and the pairs' potential, are read instead: a moon
circling a planet keeps both within their ranges.
"""

import math

import pytest

from mathematics.core.quantity import (
    METRE,
    METRE_PER_SECOND,
    METRE_PER_SECOND_SQUARED,
    SECOND,
    Quantity,
    agrees,
    decimal,
)
from mathematics.geometry.vector import Vector2
from mathematics.geometry.vector import agrees as vectors_agree
from mathematics.core.units_dynamics import KILOGRAM, NEWTON
from physics.gravitation import gravity
from physics.gravitation.units import G
from registry_checks import missing_tests, numbered, uncited_enforcers
from simulation.observables import readings
from simulation.epistemic.assumptions import TIER5_ASSUMPTIONS
from simulation.scene import Scene

MS, MS2 = METRE_PER_SECOND, METRE_PER_SECOND_SQUARED
EARTH = Vector2(0.0 * MS2, decimal("-9.8", MS2))


def at(x, y="0"):
    return Vector2(decimal(x, METRE), decimal(y, METRE))


def test_a_ball_falling_100s_under_verlet_keeps_its_energy_and_passes_every_check():
    scene = Scene(step_size=decimal("0.1", SECOND), axes=2)
    scene.set_integrator("velocity verlet")
    scene.set_gravity(EARTH)
    ball = scene.add_body(
        "Ball", x=at("0", "20"), v=Vector2(0.0 * MS, 0.0 * MS), mass=decimal("1", KILOGRAM)
    )
    start = readings.system_energy(scene)
    scene.stop_at_time(decimal("100", SECOND))
    assert scene.run()  # every step checked against the closed form

    now = readings.system_energy(scene)
    assert abs(now["value"] - start["value"]) <= 1e-6 * abs(start["value"])
    reading = scene.reading(ball.id)
    assert vectors_agree(reading.x, reading.calculator_x)
    # Verlet is exact under a constant acceleration: its range is the rounding alone, a few
    # nanometres at 49 km, where explicit Euler declares 1/2 |a| dt^2 a step, 49 m in all
    assert reading.x[1].radius < 1e-8


def test_symplectic_euler_under_a_field_is_checked_step_by_step_its_error_declared():
    scene = Scene(step_size=decimal("0.01", SECOND), axes=2)
    scene.set_integrator("symplectic euler")
    scene.set_gravity(EARTH)
    ball = scene.add_body(
        "Ball", x=at("0", "20"), v=Vector2(0.0 * MS, 0.0 * MS), mass=decimal("1", KILOGRAM)
    )
    landing = scene.watch_position(ball.id, 0.0 * METRE, axis=1)
    scene.stop_when(landing)
    assert scene.run()
    [event] = scene.occurrences(landing)
    assert event.validated is True


def orbit(method="velocity verlet"):
    """A 1 kg moon circling a 1e12 kg planet 10 m away, both free, pulling each other."""
    scene = Scene(step_size=decimal("0.05", SECOND), axes=2)
    scene.set_integrator(method)
    scene.set_gravitation(True)
    planet_mass, moon_mass = decimal("1e12", KILOGRAM), decimal("1", KILOGRAM)
    speed = gravity.circular_speed(planet_mass + moon_mass, decimal("10", METRE))
    planet = scene.add_body(
        "Planet", x=at("0"), v=Vector2(0.0 * MS, -speed * (moon_mass / planet_mass)),
        mass=planet_mass,
    )  # fmt: skip
    moon = scene.add_body("Moon", x=at("10"), v=Vector2(0.0 * MS, speed), mass=moon_mass)
    return scene, planet, moon


def test_a_moon_circling_a_planet_keeps_the_systems_momentum_and_energy():
    scene, planet, moon = orbit()
    momentum_start, energy_start = scene.total_momentum(), readings.system_energy(scene)
    for _ in range(500):  # 25 s, about one orbit
        scene.step()

    assert vectors_agree(scene.total_momentum(), momentum_start)
    now = readings.system_energy(scene)
    assert abs(now["value"] - energy_start["value"]) < 1e-3 * abs(energy_start["value"])
    assert abs(scene.reading(moon.id).x[0].value - 10.0) < 0.5  # round again, near its start


def test_under_gravitation_there_is_no_calculator_and_events_are_undetermined():
    scene, planet, moon = orbit()
    crossing = scene.watch_position(moon.id, 0.0 * METRE, axis=0)
    for _ in range(200):  # past a quarter turn
        scene.step()
    reading = scene.reading(moon.id)
    assert reading.calculator_x is None and scene.agrees_with_calculator(moon.id) is None
    [event] = scene.occurrences(crossing)
    assert event.validated is None and "closed form" in event.reason
    with pytest.raises(ValueError):
        readings.error_history(scene, moon.id)
    body = readings.snapshot(scene)["objects"][1]
    assert body["calculator_x"] is None and body["agrees"] is None


def test_a_copy_of_a_scene_under_gravitation_steps_on_its_own_forces():
    scene, planet, moon = orbit()
    for _ in range(10):
        scene.step()
    pushed, plain = scene.copy(), scene.copy()
    push = Vector2(decimal("1", NEWTON), 0.0 * NEWTON)
    pushed.set_force(moon.id, "push", push)
    for twin in (pushed, plain):
        for _ in range(10):
            twin.step()

    assert agrees(scene.time, decimal("0.5", SECOND))  # the scene itself has not moved
    gained = pushed.reading(moon.id).x[0].value - plain.reading(moon.id).x[0].value
    assert 0.0 < gained < 0.5 * 1.0 * 0.5**2 * 1.01  # at most 1/2 (F/m) t^2: the push, its own
    assert scene.forces(moon.id) == {}


def test_each_pull_is_a_force_on_the_body_and_the_net_force_includes_them():
    scene, planet, moon = orbit()
    [pull] = scene.pulls(moon.id).values()
    expected = gravity.force(moon.mass, at("10"), planet.mass, at("0"))
    assert vectors_agree(pull, expected) and pull[0].value < 0.0  # toward the planet
    assert vectors_agree(scene.net_force(moon.id), expected)
    assert vectors_agree(scene.pulls(planet.id)[moon.id], -expected)  # equal and opposite
    body = readings.snapshot(scene)["objects"][1]
    assert list(body["pulls"]) == ["Planet"]
    flat = Scene(step_size=decimal("0.01", SECOND), axes=2)
    alone = flat.add_body("Ball", x=at("0"), v=Vector2(0.0 * MS, 0.0 * MS), mass=moon.mass)
    assert flat.pulls(alone.id) == {}


def test_the_system_reading_holds_its_momentum_and_energy_beside_their_start():
    scene, planet, moon = orbit()
    for _ in range(100):
        scene.step()
    system = readings.system(scene)
    assert system["bodies"] == 2 and system["momentum_kept"] is True
    assert system["energy_kept"] is True
    assert abs(system["mechanical"]["value"] - system["mechanical_start"]["value"]) < 1e-3
    history = readings.system_history(scene)
    assert len(history) == 101 and history[0]["time"] == 0.0
    assert history[0]["mechanical"]["value"] == system["mechanical_nominal_start"]["value"]
    euler, _, _ = orbit("explicit euler")
    for _ in range(500):
        euler.step()
    drifted = readings.system(euler)
    gained = drifted["mechanical_nominal"]["value"] - drifted["mechanical_nominal_start"]["value"]
    assert gained > 0.0  # the run's own energy climbs


def test_explicit_euler_in_orbit_gains_energy_every_turn():
    scene, _, _ = orbit("explicit euler")
    start = readings.system_energy(scene, nominal=True)["value"]
    for _ in range(500):
        scene.step()
    assert readings.system_energy(scene, nominal=True)["value"] > start


def test_explicit_eulers_reading_holds_the_closed_form_orbit_at_every_step():
    # A5.6, A5.9: the moon's reading states its place as a range, the World's estimate
    # of the truncation beside its proven inputs' part. Two bodies on a circle about
    # their centre of mass have a closed form: the moon at c + M / (M + m) r (cos wt,
    # sin wt), w = sqrt(G (M + m) / r^3), c the centre of mass, G at its middle. The
    # start's relative speed is the circle's times 1 + m / M, 1e-12 over it, which moves
    # the moon less than 1e-9 m in a turn: the closed form is given that range. Under
    # forward Euler, at 0.05 s a step, the reading holds it at every step of one turn.
    scene, planet, moon = orbit("explicit euler")
    big, small = 1e12, 1.0
    rate = math.sqrt(G.value * (big + small) / 1000.0)
    centre, arm = 10.0 * small / (big + small), 10.0 * big / (big + small)
    for k in range(1, 487):  # 24.3 s, one turn
        scene.step()
        t = 0.05 * k
        turned = Vector2(Quantity(centre + arm * math.cos(rate * t), METRE, 1e-9),
                         Quantity(arm * math.sin(rate * t), METRE, 1e-9))  # fmt: skip
        assert vectors_agree(scene.reading(moon.id).x, turned), k


def test_the_integrator_is_chosen_before_a_run_and_gravitation_at_any_moment():
    scene = Scene(step_size=decimal("0.01", SECOND), axes=2)
    with pytest.raises(ValueError):
        scene.set_integrator("runge kutta 9")
    scene.add_body("Ball", x=at("0"), v=Vector2(0.0 * MS, 0.0 * MS), mass=decimal("1", KILOGRAM))
    scene.step()
    with pytest.raises(ValueError):
        scene.set_integrator("velocity verlet")
    assert scene.integrator == "explicit euler"
    scene.set_gravitation(True)  # a field of the environment may be turned on at any moment
    assert scene.gravitation is True and scene.members("gravitation") == [scene.objects()[0].id]


def test_every_tier_5_simulation_assumption_names_code_that_cites_it_and_a_test_that_exists():
    ids = [assumption.id for assumption in TIER5_ASSUMPTIONS]
    assert numbered(ids, 5)
    assert uncited_enforcers(TIER5_ASSUMPTIONS) == []
    assert missing_tests(TIER5_ASSUMPTIONS) == []
    held = {entry["id"]: entry for entry in readings.assumptions_held()}
    assert all(held[i]["tier"] == 5 and held[i]["layer"] == "simulation" for i in ids)
    assert held["A5.1"]["tier"] == 5
    assert agrees(decimal("1", SECOND), decimal("1", SECOND))


def test_the_worlds_estimate_is_read_trusted_until_the_step_its_premise_fails():
    # A5.6: the satellite under forward Euler at 60 s a step, 100 steps a period. The reading
    # is None before a step, trusted through step 146 and untrusted from step 147 on, the
    # moment kept; under a uniform field there is nothing to read.
    from simulation import presets

    scene = presets.load(presets.find_preset("SATELLITE_EULER"))
    assert readings.world_estimate(scene) is None
    for _ in range(146):
        scene.step()
    found = readings.world_estimate(scene)
    assert found["trusted"] and found["share"] <= found["limit"] == 0.5
    scene.step()
    found = readings.world_estimate(scene)
    assert not found["trusted"] and found["left_step"] == 147
    assert found["left_at"]["value"] == pytest.approx(8820.0)
    assert "no longer trustworthy from t = 8820 s" in found["text"]
    scene.step()
    assert readings.world_estimate(scene)["left_step"] == 147
    falling = presets.load(presets.find_preset("SYMPLECTIC_FALL"))
    falling.step()
    assert readings.world_estimate(falling) is None


def test_the_laws_table_says_from_when_its_verdicts_rest_on_untrusted_ranges():
    # A5.6, A5.32: a law's verdict is read from the ranges. On the satellite under forward
    # Euler every row reads its ranges trusted through step 146; from step 147, t = 8820 s,
    # each row names the moment and the assumption whose check rose (A5.6, by the share).
    from simulation import presets

    scene = presets.load(presets.find_preset("SATELLITE_EULER"))
    for _ in range(146):
        scene.step()
    assert all(row["untrusted"] is None for row in readings.laws(scene))
    scene.step()
    rows = readings.laws(scene)
    assert rows and all(row["untrusted"]["ids"] == ["A5.6"] for row in rows)
    assert all(row["untrusted"]["at"]["value"] == pytest.approx(8820.0) for row in rows)


def test_a_close_pass_under_verlet_flags_its_first_step_by_the_turn_in_the_laws_table():
    # A5.32: a 1 kg body at periapsis of an ellipse of eccentricity 0.95, semi-major axis
    # 10 m, about 1e12 kg, which moves 1e-12 as far, under Verlet at 200 steps a period (0.1216 s). Its first
    # step turns it 3.92 rad, past 0.379: the step's flag rises, the reading names the turn,
    # and the Laws table's rows read their ranges untrusted from t = 0.1216 s (A5.6, A5.32).
    semi_major, e = decimal("10", METRE), 0.95
    centre = decimal("1e12", KILOGRAM)
    periapsis = semi_major * (1.0 - e)
    speed = gravity.circular_speed(centre, periapsis) * math.sqrt(1.0 + e)
    dt = gravity.period(centre, semi_major) * (1.0 / 200)
    scene = Scene(step_size=dt, axes=2)
    scene.set_integrator("velocity verlet")
    scene.add_body("Centre", x=at("0"), v=Vector2(0.0 * MS, 0.0 * MS), mass=centre)
    scene.add_body("Moon", x=Vector2(periapsis, 0.0 * METRE), v=Vector2(0.0 * MS, speed),
                   mass=decimal("1", KILOGRAM))  # fmt: skip
    scene.set_gravitation(True)
    scene.step()
    found = readings.world_estimate(scene)
    assert found["turn_passed"] and found["steps_past_turn"] == 1 and found["left_by"] == "turn"
    assert found["turn"] == pytest.approx(3.92, abs=0.01)
    rows = readings.laws(scene)
    assert rows and all(row["untrusted"]["ids"] == ["A5.6", "A5.32"] for row in rows)
    assert all(row["untrusted"]["at"]["value"] == pytest.approx(dt.value) for row in rows)


def test_escape_speed_raises_no_step_flag_on_its_hyperbolic_run():
    # A5.32: ESCAPE_SPEED's probes leave the Earth straight up and straight down, so their pulls
    # on the Earth cancel at the start. Before the pull rate read each pair by its own crossing
    # rate (re-opening 19, commit 9a68d016) the Earth's term |(J v)_E| / |a_E| read infinite and
    # three of the first 60 steps were flagged. The fast probe's pair with the Earth is, on the
    # middle values, a radial hyperbola of |a| = 1.65e14 m, read under the nearest-mass
    # assumption; its turn is the pair's crossing rate 2 v / r = 3.5e-3 /s, 0.0351 at the first
    # 10 s step, and no step of the first 30 raises a flag (the full run, 954 steps, is read by
    # tools/run_preset.py; docs/notes/tier_notes/tier5.md, "The angular bound, and the radial escape").
    from simulation import presets

    scene = presets.load(presets.find_preset("ESCAPE_SPEED"))
    for _ in range(30):
        scene.step()
    world = scene.world()
    assert world.unproven is None and world.steps_past_turn == 0
    assert world.estimate_left is None and world.worst_turn == pytest.approx(0.0351, abs=1e-4)
    assert readings.world_estimate(scene)["trusted"]
