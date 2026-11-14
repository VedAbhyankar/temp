"""Tier 12's trigger to leave: a gas of electrons at 10⁹ K, in which Maxwell and Boltzmann's
distribution, Newton's mechanics read statistically, gives one electron in twenty a speed
above the speed of light. Tier 13b's plan opens on it.

The build function calls the Scene's public methods and nothing else, so its explainer can
show the very same code.
"""

from engine.tier0_kinematics_scalar.quantity import METRE, SECOND, decimal
from engine.tier1_vectors.vector import Vector
from engine.tier11a_charge.units import ELECTRON_MASS
from engine.tier12_thermodynamics.units import KELVIN
from simulation.presets.preset import Preset


def hot_electron_gas(scene):
    scene.set_axes(2)
    scene.set_step_size(decimal("1e-20", SECOND))
    side = decimal("1e-9", METRE)
    scene.add_gas("Electrons at 1e9 K", 10_000, Vector(side, side), decimal("1e9", KELVIN),
                  ELECTRON_MASS, decimal("1e-15", METRE), seed=1)  # fmt: skip
    scene.stop_at_time(decimal("1e-19", SECOND))


TIER12_TRIGGER_PRESETS = [
    Preset(
        "HOT_ELECTRON_GAS",
        "Electrons faster than light",
        "10 000 electrons as a gas at 10^9 K, where k T is a sixth of m c^2: Maxwell and "
        "Boltzmann's distribution gives 516 of them speeds above the speed of light, and the "
        "scene's Newtonian gas holds as many. Bertozzi's electrons at 15 MeV move slower than "
        "light. Tier 12 has no c in its mechanics: the trigger to Tier 13b.",
        hot_electron_gas,
        focus="Electrons at 1e9 K",
        view="plane",
        tier=12,
    ),
]
