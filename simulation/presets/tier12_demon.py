"""Tier 12's presets of Maxwell's demon: Szilard's engine of one argon atom, its memory wiped
every turn or kept, slow and in a hurry.

Each build function calls the Scene's public methods and nothing else, so its explainer can
show the very same code.
"""

from engine.tier0_kinematics_scalar.quantity import METRE, METRE_PER_SECOND, SECOND, decimal
from engine.tier12_thermodynamics.units import KELVIN
from simulation.presets.preset import Preset


def szilard(scene):
    scene.set_step_size(decimal("2e-6", SECOND))
    scene.add_szilard_engine("Szilard's engine", decimal("300", KELVIN), decimal("1e-6", METRE),
                             decimal("0.5", METRE_PER_SECOND), erase=True, seed=1)  # fmt: skip
    scene.stop_at_time(decimal("2e-3", SECOND))


def unpaid(scene):
    scene.set_step_size(decimal("1e-6", SECOND))
    scene.add_szilard_engine("A demon who never forgets", decimal("300", KELVIN),
                             decimal("1e-6", METRE), decimal("0.5", METRE_PER_SECOND),
                             erase=False, seed=1)  # fmt: skip
    scene.stop_at_time(decimal("1e-3", SECOND))


def hurried(scene):
    scene.set_step_size(decimal("4e-8", SECOND))
    for name, speed, seed in (("At 2.5 m/s", "2.5", 1), ("At 25 m/s", "25", 2)):
        scene.add_szilard_engine(name, decimal("300", KELVIN), decimal("1e-6", METRE),
                                 decimal(speed, METRE_PER_SECOND), erase=True, seed=seed)  # fmt: skip
    scene.stop_at_time(decimal("1.6e-4", SECOND))


def _demon(key, name, description, build, focus):
    return Preset(key, name, description, build, focus=focus, view="systems", tier=12)


TIER12_DEMON_PRESETS = [
    _demon(
        "SZILARD_ENGINE",
        "Szilard's engine and the price of a bit",
        "A demon looks which half of a cylinder one argon atom is in, and lets it push a "
        "partition out against a bath at 300 K: 0.994 kT ln 2 of work a turn. Wiping the "
        "demon's memory costs 1.013 kT ln 2. Over 1000 turns the books balance, and the "
        "second law stands.",
        szilard,
        "Szilard's engine",
    ),
    _demon(
        "DEMON_WHO_NEVER_FORGETS",
        "A demon who never forgets",
        "The same engine, its memory never wiped: 1000 turns draw 0.996 kT ln 2 of work each "
        "from a single bath, the second law broken, until the reader counts the 1000 bits the "
        "demon has written and must one day erase.",
        unpaid,
        "A demon who never forgets",
    ),
    _demon(
        "SZILARD_IN_A_HURRY",
        "Szilard's engine in a hurry",
        "Partitions at 2.5 and 25 m/s: the atom lags the bath, the work falls to 0.88 and "
        "0.60 kT ln 2 and the erasure rises to 1.03 and 1.33. A fast demon loses more than it "
        "wins, as every engine run fast does.",
        hurried,
        "At 25 m/s",
    ),
]
