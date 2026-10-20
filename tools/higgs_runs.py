"""The abelian Higgs slice's runs (slice 27, A17c.8 to A17c.12), printed as the tables of
docs/tier_notes/tier17c.md, section "The Higgs slice".

    python tools/higgs_runs.py          the full runs (8 by 8 torus, 6000 sweeps after 1000 settling)
    python tools/higgs_runs.py --quick  a shorter look, for checking only

Standard library and the engine only. Every seed is fixed, so the output repeats bit for bit.
"""

import argparse
import math
import random
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))

from engine.tier17c_lattice import higgs  # noqa: E402
from engine.tier17c_lattice import u1_lattice as u1  # noqa: E402

SIDE = 8
BETA = 1.0
KAPPAS = (0.0, 0.25, 0.5, 1.0, 1.5, 2.0, 3.0)


def gauge_invariance_line(seed):
    """|S after - S before| for a random configuration and a random gauge function (A17c.9)."""
    rng = random.Random(seed)
    links = u1.random_links(SIDE, rng.random)
    phases = higgs.random_phases(SIDE, rng.random)
    alpha = [rng.uniform(-math.pi, math.pi) for _ in range(SIDE * SIDE)]
    before = higgs.action(links, phases, SIDE, BETA, 1.3)
    moved_links, moved_phases = higgs.gauge_transform(links, phases, SIDE, alpha)
    after = higgs.action(moved_links, moved_phases, SIDE, BETA, 1.3)
    print(f"gauge invariance (A17c.9): |S' - S| = {abs(after - before):.3e} on {SIDE * SIDE} sites"
          f" at beta {BETA}, kappa 1.3 (tolerance 1e-12 per site)")


def crossover(sweeps, settle):
    print("| kappa | C(1) | C(2) | C(3) | C(4) | xi (sites) | error | sqrt(kappa/beta) | passage criterion |")
    print("|---|---|---|---|---|---|---|---|---|")
    for i, kappa in enumerate(KAPPAS):
        series = higgs.run(SIDE, BETA, kappa, 1.2, 0.9, sweeps, settle, random.Random(100 + i).random,
                           seed=100 + i, rmax=4, orbit_moves=True)
        cells = [f"{higgs.correlator_estimate(series, r).mean:.4f} ({higgs.correlator_estimate(series, r).error:.4f})"
                 for r in (1, 2, 3, 4)]
        try:
            fit = higgs.screening_length(series)
            xi = f"{fit['xi']:.3f}"
            err = f"{fit['error']:.3f}"
            passage = higgs.passage_criterion(fit["xi"], SIDE)["met"]
        except ValueError as refusal:
            xi, err, passage = "none", str(refusal)[:40], "-"
        tree = higgs.tree_level_mass_in_lattice_units(kappa, BETA) if kappa > 0 else 0.0
        print(f"| {kappa} | " + " | ".join(cells) + f" | {xi} | {err} | {tree:.3f} | {passage} |")


def elitzur(sweeps, settle):
    rng = random.Random(77)
    links = u1.random_links(SIDE, rng.random)
    phases = higgs.random_phases(SIDE, rng.random)
    mean, _ = higgs.elitzur_orbit_mean(links, phases, SIDE, BETA, 1.5, copies=8)
    print(f"Elitzur, orbit average of Re phi over 8 copies: {mean:.3e}")
    for orbit in (False, True):
        series = higgs.run(SIDE, BETA, 1.5, 1.2, 0.9, sweeps, settle, random.Random(55).random,
                           seed=55, rmax=4, orbit_moves=orbit)
        phase = higgs.phase_estimate(series)
        hop = higgs.hop_estimate(series)
        print(f"kappa 1.5, orbit moves {orbit}: <Re phi> = {phase.mean:+.4f} +- {phase.error:.4f}"
              f" ({abs(phase.mean) / phase.error:.1f} sigma from zero); <Re phi* U phi> = {hop.mean:.4f}"
              f" +- {hop.error:.4f}")


def main():
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--quick", action="store_true")
    args = parser.parse_args()
    sweeps, settle = (600, 200) if args.quick else (6000, 1000)
    gauge_invariance_line(5)
    crossover(sweeps, settle)
    elitzur(sweeps, settle)


if __name__ == "__main__":
    main()
