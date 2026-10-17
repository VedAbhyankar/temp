"""Tier 17c's presets: the two-dimensional Ising model's critical coupling by Monte Carlo, read as Binder's
crossing of two lattice sizes, against Onsager's exact 2 / ln(1 + sqrt 2), and the drift of that crossing with the
size of the lattices.

Each build places the lattices at Onsager's t_c in the Scene (Tier 12's Metropolis lattices, so the world is on
the screen), and the figures come from the runs of `engine.tier17c_lattice.criticality`: a chain per size and
temperature, read through the run cache (simulation/run_cache.py), its crossing with the jackknife's standard error.
The statistical sigma is the jackknife's; Onsager's value is an exact closed form with its proven range.
"""

from engine.tier0_kinematics_scalar.quantity import DIMENSIONLESS, SECOND, Quantity, decimal
from engine.tier12_thermodynamics import ising_exact
from engine.tier0_kinematics_scalar.records import Measurement, Source
from engine.tier17c_lattice import criticality as crit
from simulation import run_cache
from simulation.presets.preset import Preset

SWEEP = decimal("1e-12", SECOND)  # a sweep stands for 1 ps of the clock (A12.69), as Tier 12's lattices
STEP = decimal("1e-11", SECOND)  # ten sweeps a step
GRID = [round(2.20 + 0.02 * k, 2) for k in range(8)]  # kT/J from 2.20 to 2.34, around Onsager's 2.269
SETTLE = 2000  # sweeps discarded before a chain is sampled (A17c.1)
SAMPLES = 20000  # sweeps sampled per temperature (A17c.1)
BLOCKS = 20  # jackknife blocks (A12.62)


def _onsager():
    """Onsager's kT_c/J as the exact closed form's proven range (A0.48)."""
    return ising_exact.critical_temperature()


def _chain_series(side):
    """Each temperature's chain on a side x side torus, seeded by its size and grid position, through the cache."""
    def compute():
        import random

        return {
            t: crit.run_chain(side, t, SAMPLES, SETTLE, random.Random(1000 * side + k).random,
                              seed=1000 * side + k)  # fmt: skip
            for k, t in enumerate(GRID)
        }

    return run_cache.cached(f"tier17c chains side {side}", {"grid": GRID, "samples": SAMPLES,
                            "settle": SETTLE}, compute)  # fmt: skip


def _crossing(pair):
    """The Binder crossing of two sizes as a Measurement of this run: its value, and the jackknife's standard error
    as its sigma, a statistical figure and no proven range (A0.40, A12.62)."""
    def compute():
        series = {side: [_chain_series(side)[t] for t in GRID] for side in pair}
        found = crit.crossing_estimate(series, GRID, pair, blocks=BLOCKS)
        return (found.mean, found.error)

    mean, error = run_cache.cached(f"tier17c crossing {pair}", {"grid": GRID, "samples": SAMPLES,
                                   "settle": SETTLE, "blocks": BLOCKS}, compute)  # fmt: skip
    return Measurement(
        f"Binder crossing of {pair[0]} and {pair[1]} a side, kT_c/J",
        Quantity(mean, DIMENSIONLESS),
        Quantity(error, DIMENSIONLESS),
        Source("this run: Metropolis chains of engine.tier17c_lattice.criticality",
               where=f"{SAMPLES} sweeps after {SETTLE}, at kT/J {GRID[0]} to {GRID[-1]}"),
        basis=f"jackknife over {BLOCKS} blocks",
    )


def _place(scene, sides):
    scene.set_step_size(STEP)
    for side in sides:
        scene.add_spin_lattice(f"{side} x {side} at t_c", side, decimal("2.269185", DIMENSIONLESS),
                               algorithm="wolff", seed=side, sweep_time=SWEEP)  # fmt: skip
    scene.stop_at_time(decimal("1.5e-8", SECOND))


def critical_coupling(scene):
    _place(scene, (8, 16))


def finite_size_drift(scene):
    _place(scene, (4, 8, 16, 32))


def _coupling_evidence(scene):
    """Binder's crossing of 8 and 16 by Monte Carlo, beside Onsager's exact kT_c/J."""
    return [("Onsager's exact kT_c/J = 2/ln(1 + sqrt 2)", _onsager(), _crossing((8, 16)))]


def _drift_evidence(scene):
    """The crossings of neighbouring sizes, each beside Onsager's exact value: the drift with the size."""
    return [(f"Crossing of {small} and {large} against Onsager's kT_c/J", _onsager(), _crossing((small, large)))
            for small, large in ((4, 8), (8, 16), (16, 32))]  # fmt: skip


def _ising(key, name, description, build, focus, evidence):
    return Preset(key, name, description, build, focus=focus, view="systems", tier="17c",
                  evidence=evidence)  # fmt: skip


TIER17C_PRESETS = [
    _ising(
        "ISING_CRITICAL_COUPLING_BY_MONTE_CARLO",
        "Onsager's critical coupling from Monte Carlo",
        "Lattices of 8 and 16 a side at Onsager's kT_c/J: the crossing of their Binder cumulants, found by "
        "Metropolis chains and its jackknife standard error, set beside the exact 2/ln(1 + sqrt 2).",
        critical_coupling,
        "16 x 16 at t_c",
        _coupling_evidence,
    ),
    _ising(
        "ISING_FINITE_SIZE_DRIFT",
        "The crossing's drift with the size",
        "Lattices of 4, 8, 16 and 32 a side at Onsager's t_c: each neighbouring pair's Binder crossing, with its "
        "standard error, against the infinite lattice's value. The drift is the finite-size shift.",
        finite_size_drift,
        "32 x 32 at t_c",
        _drift_evidence,
    ),
]
