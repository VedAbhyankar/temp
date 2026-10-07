"""Tier 12's presets of fluctuations: the count of molecules in half a box, wandering about its
mean by an amount the gas's compressibility fixes, in a plane and in space.

Each build function calls the Scene's public methods and nothing else, so its explainer can
show the very same code.
"""

from engine.tier0_kinematics_scalar.quantity import METRE, SECOND, decimal
from engine.tier1_vectors.vector import Vector
from engine.tier2_dynamics.units import KILOGRAM
from engine.tier12_thermodynamics.units import KELVIN
from simulation.presets.preset import Preset

ARGON = "6.6335e-26"  # kg: argon's 39.948 u
DIAMETER = "0.34e-9"  # m: chosen, argon-like


def counts_in_half_a_box(scene):
    scene.set_axes(2)
    scene.set_step_size(decimal("20e-12", SECOND))
    for name, side, corner in (("Dilute, packing 0.02", "42.6e-9", "0"),
                               ("Crowded, packing 0.15", "15.56e-9", "50e-9")):  # fmt: skip
        size = decimal(side, METRE)
        scene.add_gas(
            name, 400, Vector(size, size), decimal("273.15", KELVIN), decimal(ARGON, KILOGRAM),
            decimal(DIAMETER, METRE), seed=4, low=Vector(decimal(corner, METRE), 0.0 * METRE),
            settle=decimal("0.2e-9", SECOND),
        )  # fmt: skip
        scene.set_gas_snapshots(name, decimal("20e-12", SECOND))
    scene.stop_at_time(decimal("3e-9", SECOND))


def counts_in_space(scene):
    scene.set_axes(3)
    scene.set_step_size(decimal("20e-12", SECOND))
    side = decimal("5.48e-9", METRE)
    scene.add_gas(
        "Spheres, packing 0.05", 400, Vector(side, side, side), decimal("273.15", KELVIN),
        decimal(ARGON, KILOGRAM), decimal(DIAMETER, METRE), seed=5,
        settle=decimal("0.2e-9", SECOND),
    )  # fmt: skip
    scene.set_gas_snapshots("Spheres, packing 0.05", decimal("20e-12", SECOND))
    scene.stop_at_time(decimal("3e-9", SECOND))


TIER12_FLUCTUATION_PRESETS = [
    Preset(
        "COUNTS_IN_HALF_A_BOX",
        "Molecules in half a box",
        "400 argon discs in a dilute box and in a crowded one: the count in the left half "
        "wanders about 200 with a variance of N/4 times S(0), the gas's compressibility, "
        "0.92 when dilute and 0.53 when crowded. Molecules that take room crowd each other "
        "out of the fluctuations.",
        counts_in_half_a_box,
        focus="Dilute, packing 0.02",
        view="plane",
        tier=12,
    ),
    Preset(
        "COUNTS_IN_SPACE",
        "Molecules in half a box, in space",
        "400 argon spheres at a packing of 0.05: the count in half the box wanders with a "
        "variance of N/4 times Carnahan and Starling's S(0) = 0.67, two thirds of what "
        "independent points would give.",
        counts_in_space,
        focus="Spheres, packing 0.05",
        view="solid",
        tier=12,
    ),
]
