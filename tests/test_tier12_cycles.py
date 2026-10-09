"""Tier 12: heat engines, quasi-static and made of molecules.

Carnot's, Otto's, Stirling's and Diesel's cycles summed leg by leg give their closed-form
efficiencies within proven ranges, close their books of energy and entropy, and enclose
their net work on the P-V diagram. A cylinder of molecules keeps the first law rebound by
rebound, keeps T L^2 in a slow stroke along one axis, and heats only along its axis when its
molecules never meet. On the Scene's clock an engine repeats its run from its seed, and a
Carnot engine of 1000 atoms agrees with its quasi-static cycle.
"""

import math
import random
import re

import pytest

from engine.tier0_kinematics_scalar import quantity
from engine.tier0_kinematics_scalar.quantity import (
    DIMENSIONLESS,
    METRE,
    METRE_PER_SECOND,
    SECOND,
    decimal,
)
from engine.tier12_thermodynamics import cycles, piston
from engine.tier12_thermodynamics.units import BOLTZMANN, DALTON, KELVIN
from simulation import presets, readings, system_readings
from simulation.presets.tier12_engines import TIER12_ENGINE_PRESETS
from simulation.scene import Scene

NK = 400 * BOLTZMANN
HOT, COLD = decimal("600", KELVIN), decimal("300", KELVIN)
ARGON = 39.948 * DALTON.value
K = BOLTZMANN.value


def holds(found, exact):
    return found.lower <= exact <= found.upper


def ratio(text):
    return decimal(text, DIMENSIONLESS)


def test_every_cycle_closes_and_its_efficiency_equals_its_closed_form():
    small, large = decimal("1e-6", METRE), decimal("3e-6", METRE)
    for terms in (1, 2, 3, 5):
        carnot = cycles.carnot(NK, terms, HOT, COLD, small, large)
        assert holds(carnot.efficiency(), 0.5)
        assert holds(carnot.energy_change(), 0.0) and holds(carnot.entropy_change(), 0.0)
        r, gamma = ratio("8"), 1.0 + 2.0 / terms
        hottest = decimal(repr(600.0 * 8.0 ** (2.0 / terms)), KELVIN)
        otto = cycles.otto(NK, terms, COLD, large, r, hottest)
        assert holds(otto.efficiency(), 1.0 - 8.0 ** (1.0 - gamma))
        assert abs(otto.efficiency() - cycles.otto_efficiency(r, terms)).lower <= 0.0
        diesel = cycles.diesel(NK, terms, COLD, large, ratio("18"), ratio("2"))
        rho = 2.0
        exact = 1.0 - (rho**gamma - 1.0) / (gamma * (rho - 1.0) * 18.0 ** (gamma - 1.0))
        assert holds(diesel.efficiency(), exact) and holds(diesel.energy_change(), 0.0)
        for regenerator in (True, False):
            stirling = cycles.stirling(NK, terms, HOT, COLD, small, large, regenerator)
            closed = cycles.stirling_efficiency(HOT, COLD, ratio("3"), terms, regenerator)
            assert abs(stirling.efficiency() - closed).lower <= 0.0
    fridge = cycles.carnot(NK, 3, HOT, COLD, small, large).reversed()
    drawn = fridge.heat_in() / (-fridge.net_work())
    assert holds(drawn, 1.0) and holds(cycles.refrigerator_performance(HOT, COLD), 1.0)
    assert holds(cycles.curzon_ahlborn(HOT, COLD), 1.0 - math.sqrt(0.5))


def test_the_area_inside_each_cycle_is_its_net_work():
    small, large = decimal("1e-6", METRE), decimal("2e-6", METRE)
    for cycle in (
        cycles.carnot(NK, 3, HOT, COLD, small, large),
        cycles.otto(NK, 5, COLD, large, ratio("2"), decimal("1200", KELVIN)),
        cycles.diesel(NK, 5, COLD, large, ratio("4"), ratio("1.5")),
    ):
        path = cycle.path(4000)
        area = math.fsum(0.5 * (p1 + p2) * (v2 - v1) for (v1, p1), (v2, p2) in zip(path, path[1:]))
        assert abs(area / cycle.net_work().value - 1.0) < 1e-6


def test_a_cycle_that_does_not_close_or_a_heating_that_cools_is_refused():
    small, large = decimal("1e-6", METRE), decimal("2e-6", METRE)
    open_legs = [cycles.isothermal(NK, 1, HOT, small, large)]
    with pytest.raises(ValueError, match="away from their start"):
        cycles.Cycle("open", NK, 1, open_legs)
    with pytest.raises(ValueError, match="above T_3"):
        cycles.otto(NK, 1, COLD, large, ratio("4"), decimal("1200", KELVIN))
    with pytest.raises(ValueError, match="above 0 K"):
        cycles.isothermal(NK, 1, decimal("0", KELVIN), small, large)


def test_the_piston_gas_keeps_the_first_law_rebound_by_rebound():
    stream = random.Random(4).random
    places, velocities, across = piston.thermal_start(300, ARGON, 600.0, 1e-6, 3, stream, K)
    gas = piston.PistonGas(ARGON, places, velocities, 1e-6, 3, across)
    start = gas.energy()
    for duration, speed, bath in ((3e-7, 3.0, 600.0), (2e-7, 3.0, None), (3e-7, -2.0, 300.0)):
        gas.advance(duration, speed, bath, stream, K)
    change, books, bound = gas.books(start)
    assert gas.rebounds > 10_000 and abs(change - books) <= bound
    assert bound < 1e-12 * start
    with pytest.raises(ValueError, match="end wall"):
        gas.advance(1e-6, -2.0)


def test_a_slow_stroke_keeps_t_l_squared_in_one_axis():
    stream = random.Random(5).random
    places, velocities, _ = piston.thermal_start(2000, ARGON, 300.0, 1e-6, 1, stream, K)
    gas = piston.PistonGas(ARGON, places, velocities, 1e-6)
    before = gas.temperature(K)
    gas.advance(1e-6 / 0.5, -0.25, None)  # halve the length at 0.1 percent of the speed
    assert abs(gas.temperature(K) / before - 4.0) < 0.01


def test_molecules_that_never_meet_are_heated_along_the_axis_alone():
    stream = random.Random(6).random
    places, velocities, across = piston.thermal_start(2000, ARGON, 300.0, 1e-6, 3, stream, K)
    gas = piston.PistonGas(ARGON, places, velocities, 1e-6, 3, across)
    before, sideways = gas.temperature(K), gas.temperature_across(K)
    gas.advance(1e-6 / 0.5, -0.25, None)
    assert abs(gas.temperature(K) / before - 4.0) < 0.01
    assert gas.temperature_across(K) == sideways
    with pytest.raises(ValueError, match="no motion across"):
        piston.PistonGas(ARGON, [0.5e-6], [1.0], 1e-6, 1, [1.0])


def engine_scene(seed=1):
    scene = Scene()
    scene.set_step_size(decimal("1e-8", SECOND))
    scene.add_heat_engine("Engine", "carnot", HOT, COLD, decimal("1e-6", METRE),
                          decimal("2e-6", METRE), decimal("7", METRE_PER_SECOND), count=100,
                          seed=seed)  # fmt: skip
    return scene


def test_an_engine_on_the_scenes_clock_repeats_its_run_from_its_seed():
    scene = engine_scene()
    engine = scene.system("Engine")
    steps = math.ceil(2 * engine.turn_time / 1e-8)
    for _ in range(steps):
        scene.step()
    first = [turn["work"] for turn in engine.finished]
    assert len(first) == 2 and engine.record["time"][-1] == pytest.approx(steps * 1e-8)
    scene.reset()
    for _ in range(steps):
        scene.step()
    assert [turn["work"] for turn in engine.finished] == first
    with pytest.raises(ValueError, match="hot bath lies above"):
        scene.add_heat_engine("Backwards", "carnot", COLD, HOT, decimal("1e-6", METRE),
                              decimal("2e-6", METRE), decimal("7", METRE_PER_SECOND))  # fmt: skip


def test_a_carnot_engine_of_molecules_agrees_with_its_quasi_static_cycle():
    scene = presets.load(presets.find_preset("CARNOT_ENGINE"))
    assert scene.run()
    row = system_readings.heat_engine(scene, "Carnot engine")
    assert row["turns"] == 4 and row["average"][0] < 0.5
    verdicts = {p["theory"]: p["verdict"] for p in row["predictions"]}
    assert verdicts["the quasi-static Carnot cycle"] == "agrees"


SECTIONS = ("**The question.**", "**The calculator's answer.**", "**In the scene.**",
            "**What it shows.**", "**Try.**", "**Build it yourself.**", "**Sources.**")  # fmt: skip


@pytest.mark.parametrize("preset", TIER12_ENGINE_PRESETS, ids=lambda p: p.key)
def test_each_engine_explainer_has_its_sections_and_its_code_builds_the_same_scene(preset):
    text = preset.explainer
    positions = [text.find(section) for section in SECTIONS]
    assert all(p >= 0 for p in positions) and positions == sorted(positions), preset.key
    [code] = re.findall(r"```python\n(.*?)```", text, re.DOTALL)
    by_hand = Scene()
    exec(code, {"scene": by_hand, "KELVIN": KELVIN,
                **{name: getattr(quantity, name) for name in quantity.__all__}})  # fmt: skip
    built = presets.load(preset)
    settings = [
        (s.name, s.cycle, s.count, s.hot.value, s.cold.value, s.piston_speed.value, s.axes, s.seed)
        for s in built.systems()
    ]
    assert settings == [
        (s.name, s.cycle, s.count, s.hot.value, s.cold.value, s.piston_speed.value, s.axes, s.seed)
        for s in by_hand.systems()
    ]
    assert readings.stop_label(built) == readings.stop_label(by_hand)


def test_curzon_and_ahlborn_lie_near_the_plants_and_carnots_bound_far_above():
    rows = readings.evidence(Scene(), presets.find_preset("POWER_STATIONS"))
    verdicts = [(row["theory"].split(",")[0], row["verdict"]) for row in rows]
    assert verdicts.count(("Carnot's bound", "disagrees")) == 3
    assert verdicts.count(("Curzon and Ahlborn", "agrees")) == 3
