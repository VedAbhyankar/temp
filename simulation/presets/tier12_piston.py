"""Tier 12's presets for a piston in the gas of hard discs: the first law and the adiabat on a
slow and a fast compression, and a push carried to a far wall at the speed of sound, Newton's
isothermal speed and Laplace's adiabatic one beside it. Each build function calls the Scene's
public methods and nothing else, so its explainer can show the very same code.
"""

import math

from engine.tier0_kinematics_scalar.quantity import (
    METRE,
    METRE_PER_SECOND,
    SECOND,
    Quantity,
    decimal,
)
from engine.tier1_vectors.vector import Vector
from engine.tier2_dynamics.units import KILOGRAM
from engine.tier12_thermodynamics.units import BOLTZMANN, KELVIN
from simulation.datasets.sound import ARGON_SOUND, SPEED
from simulation.presets.preset import Preset


def piston_slow_and_fast(scene):
    scene.set_axes(2)
    scene.set_step_size(decimal("20e-12", SECOND))
    for name, side, speed, corner in (
        ("Dilute, 10 m/s", "30e-9", "10", "0"), ("Dense, 5 m/s", "9.5e-9", "5", "35e-9"),
        ("Dense, 10 m/s", "9.5e-9", "10", "50e-9"), ("Dense, 20 m/s", "9.5e-9", "20", "65e-9"),
        ("Dense, 400 m/s", "9.5e-9", "400", "80e-9"),
    ):  # fmt: skip
        size = Vector(decimal(side, METRE), decimal(side, METRE))
        scene.add_gas(
            name, 100, size, decimal("273.15", KELVIN), decimal("6.6335e-26", KILOGRAM),
            decimal("0.34e-9", METRE), seed=1, low=Vector(decimal(corner, METRE), 0.0 * METRE),
        )  # fmt: skip
        stroke = decimal(side, METRE) / 2.0  # half the box: the area halved
        rate = decimal(speed, METRE_PER_SECOND)
        scene.set_gas_piston(name, "left wall", [(stroke / rate, rate)])
    scene.stop_at_time(decimal("1.6e-9", SECOND))


def newton_against_laplace(scene):
    scene.set_axes(2)
    scene.set_step_size(decimal("10e-12", SECOND))
    length, width = decimal("60e-9", METRE), decimal("8e-9", METRE)
    for seed in range(1, 9):
        name = f"Seed {seed}"
        scene.add_gas(
            name, 264, Vector(length, width), decimal("273.15", KELVIN),
            decimal("6.6335e-26", KILOGRAM), decimal("0.34e-9", METRE), seed=seed,
            low=Vector(0.0 * METRE, decimal(f"{10 * (seed - 1)}e-9", METRE)),
        )  # fmt: skip
        push = decimal("100", METRE_PER_SECOND)  # chosen: a quarter of the sound's speed
        scene.set_gas_piston(name, "left wall", [(decimal("0.3e-9", SECOND), push)])
    scene.stop_at_time(decimal("0.24e-9", SECOND))


def argon_evidence(scene):
    """The speed of sound in argon at 273.16 K and zero pressure, Moldover's resonator, beside
    kinetic theory's adiabatic √(5kT/3m) and Newton's isothermal √(kT/m), for an atom of
    Moldover's working argon; each prediction's range is the atom's mass's one sigma, 0.8 ppm
    in m and 0.4 ppm in the speed (D12.13)."""
    measured = ARGON_SOUND["argon at 273.16 K, zero pressure, Moldover"]
    atom = ARGON_SOUND["the mass of an atom of Moldover's working argon"]
    m, share = atom.value.value, 0.5 * atom.sigma.value / atom.value.value
    k_t = BOLTZMANN.value * 273.16  # k exact since 2019
    rows = []
    for theory, gamma in (("Laplace's adiabatic sound, γ = 5/3", 5.0 / 3.0),
                          ("Newton's isothermal sound, γ = 1", 1.0)):  # fmt: skip
        speed = math.sqrt(gamma * k_t / m)
        rows.append((theory, Quantity(speed, SPEED, speed * share), measured))
    return rows


TIER12_PISTON_PRESETS = [
    Preset(
        "PISTON_SLOW_AND_SLAMMED",
        "A piston slow and slammed",
        "Five gases of 100 argon-like discs halved in area by a piston at 5 to 400 m/s: the work "
        "equals the gain of energy rebound by rebound; slow, the gas follows the adiabat of hard "
        "discs; fast, it ends hotter, and the entropy it made is counted.",
        piston_slow_and_fast,
        focus=None,
        view="plane",
        tier=12,
    ),
    Preset(
        "NEWTON_AGAINST_LAPLACE",
        "Newton against Laplace",
        "Six channels of 264 discs, each pushed at 30 m/s by a piston: the push reaches the far "
        "wall at the adiabatic speed of sound, not Newton's isothermal one; argon's measured "
        "speed beside kinetic theory's.",
        newton_against_laplace,
        focus=None,
        view="plane",
        tier=12,
        evidence=argon_evidence,
    ),
]
