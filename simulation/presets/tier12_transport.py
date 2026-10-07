"""Tier 12's presets of transport: heat carried across a gas between a hot wall and a cold one,
at two densities, beside Chapman and Enskog's conductivity and Maxwell's measurement that a
gas's viscosity does not depend on its pressure.

Each build function calls the Scene's public methods and nothing else, so its explainer can
show the very same code.
"""

from engine.tier0_kinematics_scalar.quantity import (
    DIMENSIONLESS,
    METRE,
    SECOND,
    Quantity,
    decimal,
)
from engine.tier1_vectors.vector import Vector
from engine.tier2_dynamics.units import KILOGRAM
from engine.tier12_thermodynamics.units import KELVIN
from simulation.datasets.transport import TRANSPORT, pressure_ratio
from simulation.presets.preset import Preset

ARGON = "6.6335e-26"  # kg: argon's 39.948 u
DIAMETER = "0.34e-9"  # m: chosen, argon-like


def fouriers_law(scene):
    scene.set_axes(2)
    scene.set_step_size(decimal("50e-12", SECOND))
    length, width = decimal("150e-9", METRE), decimal("20e-9", METRE)
    for name, count, corner in (("Packing 0.010", 330, "0"), ("Packing 0.005", 165, "30e-9")):
        scene.add_gas(
            name, count, Vector(length, width), decimal("300", KELVIN), decimal(ARGON, KILOGRAM),
            decimal(DIAMETER, METRE), seed=1, low=Vector(0.0 * METRE, decimal(corner, METRE)),
            settle=decimal("1.5e-9", SECOND),
        )  # fmt: skip
        scene.set_gas_wall(name, "left wall", "thermal", decimal("450", KELVIN))
        scene.set_gas_wall(name, "right wall", "thermal", decimal("150", KELVIN))
        scene.set_gas_snapshots(name, decimal("50e-12", SECOND))
    scene.stop_at_time(decimal("12e-9", SECOND))


def _maxwell_evidence(scene):
    """Kinetic theory's viscosity, the same at every density, beside Maxwell's measurement;
    and a viscosity in proportion to the density, which the measurement rules out."""
    change = TRANSPORT["relative change of air's viscosity from 0.54 to 29.3 inches of mercury"]
    ratio = pressure_ratio()
    return [
        ("kinetic theory: eta independent of the density", Quantity(0.0, DIMENSIONLESS), change),
        ("a viscosity in proportion to the density", Quantity(ratio - 1.0, DIMENSIONLESS), change),
    ]


TIER12_TRANSPORT_PRESETS = [
    Preset(
        "FOURIERS_LAW",
        "Heat across a gas, at two densities",
        "Argon discs between a wall at 450 K and one at 150 K, 150 nm apart, at two densities: "
        "heat flows from hot to cold at a rate set by the gradient, Fourier's law, and the "
        "conductivity is the same at both densities, as Chapman and Enskog's theory says and "
        "as Maxwell found for the viscosity of air from half an inch to 30 inches of mercury.",
        fouriers_law,
        focus="Packing 0.010",
        view="plane",
        tier=12,
        evidence=_maxwell_evidence,
    ),
]
