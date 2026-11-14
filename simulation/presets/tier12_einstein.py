"""Tier 12's preset of Einstein's relation: a heavy disc among light argon-like discs, free in
one run of each pair and driven by a steady force in the other; D from its wandering, μ from
its drift, and D / μ against k T.

The 120 pairs take about half an hour, so the preset replays them from a run saved with its
seed (decision 6), made by tools/long_runs.py einstein; tests/test_tier12_einstein.py re-runs pairs
of it. The build function calls the Scene's public methods and nothing else, so its
explainer can show the very same code.
"""

from engine.tier0_kinematics_scalar.quantity import (
    DIMENSIONLESS,
    METRE,
    SECOND,
    Quantity,
    decimal,
)
from engine.tier1_vectors.vector import Vector
from engine.tier2_dynamics.units import KILOGRAM, NEWTON
from engine.tier12_thermodynamics.units import KELVIN
from simulation.presets.preset import Preset

ARGON = "6.6335e-26"  # kg: argon's 39.948 u
HEAVY = "6.6335e-25"  # kg: ten argon masses, chosen
PAIRS = 120  # pairs of runs, chosen for a ratio within about ten percent
STORED = "einstein_relation_seed1"  # simulation/datasets/files/<STORED>.json


def einsteins_relation(scene, stored=STORED, pairs=PAIRS):
    scene.set_axes(2)
    scene.set_step_size(decimal("70e-12", SECOND))  # one pair of runs a step
    scene.add_einstein_pairs(
        "Heavy disc", 521, Vector(decimal("24e-9", METRE), decimal("19.7e-9", METRE)),
        decimal("273.15", KELVIN), decimal(ARGON, KILOGRAM), decimal("0.34e-9", METRE),
        decimal(HEAVY, KILOGRAM), decimal("1.7e-9", METRE), decimal("6e-12", NEWTON),
        step=decimal("1e-12", SECOND), settle=decimal("10e-12", SECOND),
        duration=decimal("60e-12", SECOND),
        start=Vector(decimal("9.9e-9", METRE), decimal("9.85e-9", METRE)),
        pairs=pairs, seed=1, stored=stored,
    )  # fmt: skip
    scene.stop_at_time(decimal("70e-12", SECOND) * pairs)


def _relation_evidence(scene):
    """Einstein's D / (μ k T) = 1 beside the run's ratio, when the run has its pairs."""
    from simulation import system_readings

    row = system_readings.einstein_relation(scene, "Heavy disc")
    if row["ratio"] is None:
        return []
    return [system_readings.einstein_evidence(row)]


TIER12_EINSTEIN_PRESETS = [
    Preset(
        "EINSTEINS_RELATION",
        "Einstein's relation: the wandering and the drift",
        "A disc ten times argon's mass and five times its width among 521 argon-like discs at "
        "273.15 K, in 120 pairs of runs: free, it wanders, and its mean squared displacement "
        "gives D; pushed by a steady 6 pN, it drifts, and its mean drift gives the mobility. "
        "D / mu is k T within the run's standard error, as Einstein's relation of 1905 says, "
        "and Epstein's drag for a disc in a thin gas sets both within a factor the run reads.",
        einsteins_relation,
        focus="Heavy disc",
        view="systems",
        tier=12,
        evidence=_relation_evidence,
    ),
]
