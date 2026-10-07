"""Tier 12's alternate universes, each a Scene.bend of the assumption it bends (A0.43): a gas
whose molecules never meet (A12.3), a demon whose memory is wiped for nothing (A12.83), and
grains no molecule of the liquid kicks (A12.90).

Each build function calls the Scene's public methods and nothing else, so its explainer can
show the very same code.
"""

from engine.tier0_kinematics_scalar.quantity import METRE, METRE_PER_SECOND, SECOND, decimal
from engine.tier1_vectors.vector import Vector
from engine.tier2_dynamics.units import KILOGRAM
from engine.tier12_thermodynamics.units import KELVIN, PASCAL_SECOND
from simulation.presets.preset import Preset

ARGON = "6.6335e-26"  # kg: argon's 39.948 u
DIAMETER = "0.34e-9"  # m: chosen, argon-like


def molecules_never_meet(scene):
    scene.bend("A12.3", False)
    scene.set_axes(2)
    scene.set_step_size(decimal("10e-12", SECOND))
    side = decimal("42.6e-9", METRE)
    scene.add_gas(
        "Argon that never meets", 400, Vector(side, side), decimal("273.15", KELVIN),
        decimal(ARGON, KILOGRAM), decimal(DIAMETER, METRE), seed=1, start="one speed",
        settle=decimal("96e-12", SECOND),
    )  # fmt: skip
    scene.set_gas_snapshots("Argon that never meets", decimal("48e-12", SECOND))
    scene.stop_at_time(decimal("1e-9", SECOND))


def demon_paid_nothing(scene):
    scene.bend("A12.83", False)
    scene.set_step_size(decimal("1e-6", SECOND))
    scene.add_szilard_engine("A demon paid nothing", decimal("300", KELVIN),
                             decimal("1e-6", METRE), decimal("0.5", METRE_PER_SECOND),
                             erase=True, seed=1)  # fmt: skip
    scene.stop_at_time(decimal("1e-3", SECOND))


def grains_unkicked(scene):
    scene.bend("A12.90", False)
    scene.set_step_size(decimal("30", SECOND))
    scene.add_brownian_grains("Grains no molecule kicks", 500, decimal("0.367e-6", METRE),
                              decimal("293.15", KELVIN), decimal("1.0e-3", PASCAL_SECOND),
                              decimal("30", SECOND), axes=2, seed=1)  # fmt: skip
    scene.stop_at_time(decimal("300", SECOND))


def _bent(key, name, description, build, focus, view):
    return Preset(key, name, description, build, focus=focus, view=view, tier=12)


TIER12_BENT_PRESETS = [
    _bent(
        "MOLECULES_NEVER_MEET",
        "A gas whose molecules never meet",
        "400 argon atoms started at one speed, in a universe where molecules pass through one "
        "another (A12.3 bent). Only the walls touch them, and a wall keeps a speed: after a "
        "nanosecond every atom has the speed it started with, and Maxwell's distribution never "
        "comes.",
        molecules_never_meet,
        "Argon that never meets",
        "plane",
    ),
    _bent(
        "DEMON_PAID_NOTHING",
        "A demon paid nothing",
        "Szilard's engine in a universe where a memory is wiped for nothing (A12.83 bent): "
        "every turn the demon looks, draws k T ln 2 of work from the one bath, and resets its "
        "record free. Kelvin's second law fails, turn after turn.",
        demon_paid_nothing,
        "A demon paid nothing",
        "systems",
    ),
    _bent(
        "GRAINS_NO_MOLECULE_KICKS",
        "Grains no molecule kicks",
        "A universe whose liquid passes through its grains (A12.90 bent): each grain keeps the "
        "velocity it had at 20 C and flies straight, 13 cm an axis in 30 s. The distance grows "
        "in proportion to t, and Einstein's relation counts no atoms.",
        grains_unkicked,
        "Grains no molecule kicks",
        "systems",
    ),
]
