"""Tier 14e.2's presets: three decay chains, each a calculator in which no body moves.

RADON_INGROWTH sets radium-226 at one atom and its daughters from zero: radon-222 grows in as radium decays, and
polonium-218 and lead-214 follow it. THORIUM_X_RECOVERY is the chain of thorium-228 and radium-224 (thorium X), the
regrowth of the separated thorium X that Rutherford and Soddy measured in 1902; its apparatus is not read, so no figure
of theirs is held. BARIUM_LANTHANUM_TRANSIENT is the pair barium-140 and lanthanum-140, in transient equilibrium: the
daughter's activity settles at 1.152 times the parent's. The readings are computed by engine/tier14e_nuclei/chains.py
from the NUBASE 2020 half-lives of simulation/datasets/decay_chains.py.
"""

import math

from engine.tier0_kinematics_scalar.quantity import METRE, METRE_PER_SECOND, SECOND, decimal
from engine.tier1_vectors.vector import Vector2
from engine.tier2_dynamics.units import KILOGRAM
from engine.tier14e_nuclei import chains
from simulation.datasets.decay_chains import half_life_s
from simulation.presets.preset import Preset

ONE_SECOND = decimal("1", SECOND)
UNIFIED_MASS_KG = 1.66053906660e-27  # kg: the unified atomic mass unit (CODATA 2018), the calculator's body mass


def _calculator(name, mass_number):
    """A plane, one second, and the nucleus `name` at rest at the origin: nothing moves."""

    def build(scene):
        scene.set_axes(2)
        scene.set_step_size(ONE_SECOND)
        origin = Vector2(decimal("0", METRE), decimal("0", METRE))
        still = Vector2(decimal("0", METRE_PER_SECOND), decimal("0", METRE_PER_SECOND))
        scene.add_body(name, origin, still, mass=decimal(f"{mass_number * UNIFIED_MASS_KG:.10e}", KILOGRAM))
        scene.stop_at_time(ONE_SECOND)

    return build


def lambdas(names):
    """The decay constants, 1/s, of the members named, from their NUBASE half-lives (A14e.4)."""
    return [math.log(2.0) / half_life_s(name) for name in names]


RADON_CHAIN = ("Ra-226", "Rn-222", "Po-218", "Pb-214")
THORIUM_X_CHAIN = ("Th-228", "Ra-224")
BARIUM_CHAIN = ("Ba-140", "La-140")

TIER14E_CHAIN_PRESETS = [
    Preset(
        "RADON_INGROWTH",
        "Radium's daughters: radon-222 grows in and holds radium's activity",
        "One atom of radium-226, with its daughters at zero: radon-222 has no atoms at the start, grows as radium decays, "
        "and reaches secular equilibrium in ten of its half-lives, 1 - 2^-10 of radium's activity. Polonium-218 and "
        "lead-214 follow it down the chain.",
        _calculator("Ra-226", 226),
        focus="Ra-226",
        view="plane",
        tier="14e",
    ),
    Preset(
        "THORIUM_X_RECOVERY",
        "Thorium X regrows after separation: the apparatus of 1902",
        "Thorium-228 gives radium-224 (thorium X): separated from its parent, the thorium X regrows toward the parent's "
        "equilibrium activity, half of it in one half-life, 3.63 days. The 1902 apparatus is not read; no figure of it is held.",
        _calculator("Th-228", 228),
        focus="Th-228",
        view="plane",
        tier="14e",
    ),
    Preset(
        "BARIUM_LANTHANUM_TRANSIENT",
        "Barium-140 and lanthanum-140: transient equilibrium, 1.152 times the parent",
        "Barium-140 (12.75 days) feeds lanthanum-140 (40.3 hours). The parent lives longer, so the daughter's activity "
        "settles at lambda_La / (lambda_La - lambda_Ba) = 1.152 times the parent's, and stays there while the parent "
        "decays. Secular equilibrium, with the activities equal, does not hold.",
        _calculator("Ba-140", 140),
        focus="Ba-140",
        view="plane",
        tier="14e",
    ),
]
