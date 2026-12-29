"""Tier 12 - a gas in the scene: 200 argon-like discs drawn from a seed run to the scene's
clock, read as a proven temperature, a statistical pressure and a distribution of speeds,
and run again bit for bit after a reset."""

from registry_checks import missing_tests, uncited_enforcers

from mathematics.core.quantity import METRE, SECOND, decimal
from mathematics.geometry.vector import Vector
from mathematics.core.units_dynamics import KILOGRAM
from physics.thermodynamics.units import KELVIN
from simulation.observables import gas_readings
from simulation.tier_assumptions.tier12_gas import ASSUMPTIONS as TIER12_GAS_ASSUMPTIONS
from simulation.scene import Scene

ARGON = decimal("6.6335e-26", KILOGRAM)
DIAMETER = decimal("0.34e-9", METRE)


def scene_with_gas(count=200, side="30.1e-9", seed=1, **settings):
    scene = Scene(step_size=decimal("10e-12", SECOND))
    scene.set_axes(2)
    size = Vector(decimal(side, METRE), decimal(side, METRE))
    temperature = decimal("273.15", KELVIN)
    scene.add_gas("argon", count, size, temperature, ARGON, DIAMETER, seed, **settings)
    return scene


def test_a_gas_reset_runs_again_bit_for_bit():
    scene = scene_with_gas(start="one speed")
    for _ in range(10):
        scene.step()
    gas = scene.gas("argon")
    first = gas.engine.places()
    assert gas.engine.now == scene.time.value and gas.engine.events > 500
    scene.reset()
    for _ in range(10):
        scene.step()
    assert gas.engine.places() == first


def test_a_box_too_dense_is_refused():
    try:
        scene_with_gas(count=400, side="5e-9")
    except ValueError as reason:
        assert "A12.23" in str(reason)
    else:
        raise AssertionError("400 discs of 0.34 nm fit no box 5 nm square")
    line = Scene()
    try:
        line.add_gas("a", 2, Vector(decimal("1e-8", METRE)), decimal("300", KELVIN), ARGON,
                     DIAMETER, 1)  # fmt: skip
    except ValueError as reason:
        assert "plane or space" in str(reason)
    else:
        raise AssertionError("a gas on a line is refused")


def test_the_readings_label_what_is_proven_and_what_is_statistical():
    scene = scene_with_gas(start="one speed", settle=decimal("100e-12", SECOND))
    scene.set_gas_snapshots("argon", decimal("48e-12", SECOND))
    for _ in range(60):
        scene.step()
    t = gas_readings.temperature(scene, "argon")
    assert t["label"] == "proven" and abs(t["value"].value - 273.15) < 1e-9
    p = gas_readings.pressure(scene, "argon")
    assert p["label"] == "statistical" and p["verdict"] == "agrees", p
    s = gas_readings.speeds(scene, "argon")
    assert s["tests"]["shell"]["verdict"] == "agrees", s["tests"]["shell"]
    hot = scene_with_gas(walls_kind="thermal", wall_temperature=decimal("300", KELVIN))
    hot.set_gas_snapshots("argon", decimal("48e-12", SECOND))
    for _ in range(50):
        hot.step()
    assert gas_readings.temperature(hot, "argon")["label"] == "statistical"


def test_every_scene_gas_assumption_names_code_that_cites_it_and_tests_that_exist():
    assert uncited_enforcers(TIER12_GAS_ASSUMPTIONS) == []
    assert missing_tests(TIER12_GAS_ASSUMPTIONS) == []


def test_a_reversed_gas_is_proven_back_at_its_start_and_kept_through_a_reset():
    """Loschmidt's reversal as a Scene call: turned at 20 ps, read at 40 ps. Every disc still
    proven holds its start in its range (A12.3, A12.5), the lost discs miss by binary64's
    roundings, and a reset runs the reversal again."""
    scene = scene_with_gas(count=100, side="21.3e-9", arithmetic="ranges")
    scene.reverse_gas("argon", at=decimal("20e-12", SECOND))
    for _ in range(4):
        scene.step()
    [turn] = gas_readings.reversals(scene, "argon")
    back = turn["return"]
    assert turn["proven"] == 1.0 and back["held"] == round(100 * back["proven"]) > 10
    assert back["rms"] < 1e-9 and len(back["lost after"]) == 100 - back["held"]
    scene.reset()
    for _ in range(4):
        scene.step()
    assert gas_readings.reversals(scene, "argon")[0]["return"] == back
    try:
        scene.reverse_gas("argon", at=decimal("10e-12", SECOND))
    except ValueError as reason:
        assert "A0.1" in str(reason)
    else:
        raise AssertionError("a reversal in the past was accepted")
