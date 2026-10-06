"""Tier 12's presets of heat engines: cylinders of argon molecules worked round Carnot's,
Stirling's and Otto's cycles, each beside the quasi-static cycle the calculator gives, and
three power stations set beside Carnot's bound.

Each build function calls the Scene's public methods and nothing else, so its explainer can
show the very same code.
"""

from engine.tier0_kinematics_scalar.quantity import METRE, METRE_PER_SECOND, SECOND, decimal
from engine.tier12_thermodynamics import cycles
from engine.tier12_thermodynamics.units import KELVIN
from simulation.datasets.engines import ENGINES, PLANTS, temperatures
from simulation.presets.preset import Preset

STEP = decimal("1e-8", SECOND)  # 10 ns: a molecule at 250 m/s crosses 2.5 um in it


def carnot_engine(scene):
    scene.set_step_size(STEP)
    scene.add_heat_engine("Carnot engine", "carnot", decimal("600", KELVIN),
                          decimal("300", KELVIN), decimal("1e-6", METRE), decimal("2e-6", METRE),
                          decimal("1.75", METRE_PER_SECOND), count=1000, seed=1)  # fmt: skip
    scene.stop_at_time(decimal("8.4e-6", SECOND))


def slow_and_fast(scene):
    scene.set_step_size(STEP)
    for name, speed, seed in (("Fast, 35 m/s", "35", 1), ("Middling, 7 m/s", "7", 2),
                              ("Slow, 1.4 m/s", "1.4", 3)):  # fmt: skip
        scene.add_heat_engine(name, "carnot", decimal("600", KELVIN), decimal("300", KELVIN),
                              decimal("1e-6", METRE), decimal("2e-6", METRE),
                              decimal(speed, METRE_PER_SECOND), count=400, seed=seed)  # fmt: skip
    scene.stop_at_time(decimal("7.9e-6", SECOND))


def stirling_engine(scene):
    scene.set_step_size(STEP)
    scene.add_heat_engine("Stirling engine", "stirling", decimal("600", KELVIN),
                          decimal("300", KELVIN), decimal("1e-6", METRE), decimal("2e-6", METRE),
                          decimal("1.75", METRE_PER_SECOND), count=1000, seed=1)  # fmt: skip
    scene.stop_at_time(decimal("7.2e-6", SECOND))


def otto_engine(scene):
    scene.set_step_size(STEP)
    scene.add_heat_engine("Otto engine", "otto", decimal("2400", KELVIN), decimal("300", KELVIN),
                          decimal("1e-6", METRE), decimal("2e-6", METRE),
                          decimal("3.5", METRE_PER_SECOND), count=1000, seed=1)  # fmt: skip
    scene.stop_at_time(decimal("4.9e-6", SECOND))


def power_station(scene):
    scene.set_step_size(STEP)
    scene.add_heat_engine("Engine at West Thurrock's temperatures", "carnot",
                          decimal("838.15", KELVIN), decimal("298.15", KELVIN),
                          decimal("1e-6", METRE), decimal("2e-6", METRE),
                          decimal("1.75", METRE_PER_SECOND), count=1000, seed=1)  # fmt: skip
    scene.stop_at_time(decimal("8.7e-6", SECOND))


def without_collisions(scene):
    scene.set_step_size(STEP)
    scene.add_heat_engine("Molecules that never meet", "carnot", decimal("600", KELVIN),
                          decimal("300", KELVIN), decimal("1e-6", METRE), decimal("2e-6", METRE),
                          decimal("3.5", METRE_PER_SECOND), count=1000, axes=3, seed=1)  # fmt: skip
    scene.stop_at_time(decimal("8.0e-6", SECOND))


def _plants_evidence(scene):
    """Carnot's bound and Curzon and Ahlborn's efficiency beside each plant's observed one."""
    rows = []
    for name, *_ in PLANTS:
        hot, cold = temperatures(name)
        measured = ENGINES[f"efficiency of {name}"]
        rows.append(("Carnot's bound, 1 - T_c/T_h", cycles.carnot_efficiency(hot, cold), measured))
        rows.append(("Curzon and Ahlborn, 1 - sqrt(T_c/T_h)", cycles.curzon_ahlborn(hot, cold),
                     measured))  # fmt: skip
    return rows


def _engine(key, name, description, build, focus, evidence=None):
    return Preset(key, name, description, build, focus=focus, view="systems", tier=12,
                  evidence=evidence)  # fmt: skip


TIER12_ENGINE_PRESETS = [
    _engine(
        "CARNOT_ENGINE",
        "An engine made of molecules",
        "1000 argon atoms in a cylinder, worked round Carnot's cycle between baths at 600 K and "
        "300 K by a piston at 1.75 m/s. Each turn turns 48 percent of the hot bath's heat into "
        "work, close to Carnot's 50 percent, and the first law balances rebound by rebound.",
        carnot_engine,
        "Carnot engine",
    ),
    _engine(
        "CARNOT_SLOW_AND_FAST",
        "Slow is efficient, fast is powerful",
        "Three Carnot engines whose pistons move at 35, 7 and 1.4 m/s. The slowest comes "
        "nearest Carnot's 50 percent and delivers the least power; the fastest wastes most of "
        "its heat and delivers the most.",
        slow_and_fast,
        "Slow, 1.4 m/s",
    ),
    _engine(
        "STIRLING_ENGINE",
        "Stirling's engine without a regenerator",
        "Stirling's cycle between 600 K and 300 K: two isotherms joined by heating and cooling at "
        "fixed volume. Without a regenerator, the heat that warms the gas at fixed volume is "
        "lost, and the efficiency falls from Carnot's 0.5 to 0.367.",
        stirling_engine,
        "Stirling engine",
    ),
    _engine(
        "OTTO_ENGINE",
        "Otto's engine and its compression ratio",
        "Otto's cycle at a compression ratio of 2 in a gas of one axis, whose gamma is 3: "
        "the efficiency 1 - r^(1 - gamma) = 0.75 is met turn after turn to four places, "
        "whatever the heat the bath gives.",
        otto_engine,
        "Otto engine",
    ),
    _engine(
        "POWER_STATIONS",
        "Three power stations and Carnot's bound",
        "A coal plant, a nuclear reactor and a geothermal plant convert 36, 30 and 16 percent "
        "of their heat into work: far below Carnot's 64, 48 and 32 percent, and close to "
        "Curzon and Ahlborn's efficiency at greatest power. Beside them, an engine of "
        "molecules runs between the coal plant's temperatures.",
        power_station,
        "Engine at West Thurrock's temperatures",
        _plants_evidence,
    ),
    _engine(
        "ENGINE_WITHOUT_COLLISIONS",
        "A universe where molecules never meet",
        "Carnot's cycle built for argon in three axes, run with atoms that never collide. The "
        "piston pushes only the motion along its axis, the baths find the gas at the wrong "
        "temperature, and the engine takes in work and gives out heat: a heater.",
        without_collisions,
        "Molecules that never meet",
    ),
]
