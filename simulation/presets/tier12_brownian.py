"""Tier 12's presets of Brownian motion: Perrin's grains under the microscope, their places
marked every 30 seconds, on a line, in a plane and in space. The universe whose liquid does
not kick them is in tier12_bent.py.

Each build function calls the Scene's public methods and nothing else, so its explainer can
show the very same code. The measurements are Perrin's, traced to the page in
simulation/datasets/brownian.py.
"""

import math

from engine.tier0_kinematics_scalar.quantity import (
    DIMENSIONLESS,
    METRE,
    SECOND,
    Quantity,
    decimal,
)
from engine.tier12_thermodynamics.units import AVOGADRO, BOLTZMANN, KELVIN, PASCAL_SECOND
from simulation.datasets.brownian import BROWNIAN
from simulation.presets.preset import Preset

INTERVAL = decimal("30", SECOND)  # Perrin's and Chaudesaigues's: a place marked every 30 s


def perrins_rings(scene):
    scene.set_step_size(INTERVAL)
    scene.add_brownian_grains("Gamboge, 0.367 um", 500, decimal("0.367e-6", METRE),
                              decimal("293.15", KELVIN), decimal("1.0e-3", PASCAL_SECOND),
                              INTERVAL, axes=2, seed=1)  # fmt: skip
    scene.stop_at_time(decimal("300", SECOND))


def chaudesaigues_on_a_line(scene):
    scene.set_axes(1)
    scene.set_step_size(INTERVAL)
    scene.add_brownian_grains("Gamboge, 0.212 um", 2000, decimal("0.212e-6", METRE),
                              decimal("290.15", KELVIN), decimal("1.1e-3", PASCAL_SECOND),
                              INTERVAL, axes=1, seed=2)  # fmt: skip
    scene.stop_at_time(decimal("120", SECOND))


def grains_in_space(scene):
    scene.set_axes(3)
    scene.set_step_size(INTERVAL)
    scene.add_brownian_grains("Gamboge in space", 1000, decimal("0.367e-6", METRE),
                              decimal("293.15", KELVIN), decimal("1.0e-3", PASCAL_SECOND),
                              INTERVAL, axes=3, seed=3)  # fmt: skip
    scene.stop_at_time(decimal("300", SECOND))


def _ratio_evidence(scene):
    """Gauss's law for a plane's displacements, ⟨r⟩/√⟨r²⟩ = √π/2, beside Perrin's 365."""
    gauss = Quantity(0.5 * math.sqrt(math.pi), DIMENSIONLESS)
    return [("Gaussian steps in a plane: <r>/sqrt<r^2> = sqrt(pi)/2", gauss,
             BROWNIAN["mean over root mean square, 365 displacements"])]  # fmt: skip


def _avogadro_evidence(scene):
    """The SI's exact N_A beside Perrin's from the displacements: series VII and the seven."""
    return _ratio_evidence(scene) + [
        ("Einstein's relation, the true N_A", AVOGADRO, BROWNIAN["Avogadro's number, series VII"]),
        ("Einstein's relation, the true N_A", AVOGADRO,
         BROWNIAN["Avogadro's number, the mean of Perrin's seven series"]),
    ]  # fmt: skip


def _line_evidence(scene):
    """Einstein's ⟨x²⟩ = 2 D t = k T t / (3π η a) at 30 s, with Chaudesaigues's grains, water
    and temperature, beside his first series."""
    radius = decimal("0.212e-6", METRE)
    viscosity = decimal("1.1e-3", PASCAL_SECOND)
    temperature = decimal("290.15", KELVIN)
    einstein = BOLTZMANN * temperature * INTERVAL / (3.0 * math.pi * viscosity * radius)
    return [("Einstein: <x^2> = k T t / (3 pi eta a)", einstein,
             BROWNIAN["mean square projection in 30 s, Chaudesaigues's first series"])]  # fmt: skip


def _brownian(key, name, description, build, focus, evidence=None):
    return Preset(key, name, description, build, focus=focus, view="systems", tier=12,
                  evidence=evidence)  # fmt: skip


TIER12_BROWNIAN_PRESETS = [
    _brownian(
        "PERRINS_RINGS",
        "Perrin's grains, marked every 30 s",
        "500 gamboge grains of radius 0.367 um in water, each place marked every 30 s as Perrin "
        "marked his: their displacements fall in rings as Gauss's law says, their mean square "
        "is Einstein's 4 D t, and from it the run counts the atoms in a mole. Perrin's own "
        "counts, and his N_A 14 percent high, beside it.",
        perrins_rings,
        "Gamboge, 0.367 um",
        _avogadro_evidence,
    ),
    _brownian(
        "CHAUDESAIGUES_ON_A_LINE",
        "Chaudesaigues's grains on one axis",
        "2000 grains of radius 0.212 um at 17 C, each displacement projected on one axis, "
        "followed for two minutes: the mean square grows as 2 D t, in proportion to t. "
        "Chaudesaigues's 50.2 um^2 at 30 s beside Einstein's 54.7.",
        chaudesaigues_on_a_line,
        "Gamboge, 0.212 um",
        _line_evidence,
    ),
    _brownian(
        "BROWNIAN_GRAINS_IN_SPACE",
        "Brownian grains in three axes",
        "Perrin's grains free in space: the mean square displacement is 6 D t, each axis 2 D t, "
        "and the mean distance is sqrt(8 / 3 pi) of the root mean square, where it is sqrt(pi) / 2 "
        "in the microscope's plane.",
        grains_in_space,
        "Gamboge in space",
    ),
]
