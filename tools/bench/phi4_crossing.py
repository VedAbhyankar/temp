"""Compute the phi^4 critical-coupling runs of Tier 17c.2 and save them with the hash of the code that made them.

    python tools/bench/phi4_crossing.py                 all 24 chains (8, 16, 32 a side, eight kappa each), about 20 minutes
                                                  on 8 cores, then the record simulation/presets/runs/PHI4_CRITICAL_COUPLING.json
    python tools/bench/phi4_crossing.py --analyse       read the saved record and print its readings (no chains run)
    python tools/bench/phi4_crossing.py --workers 4     the same on fewer cores

Each chain is phi4.run_chain at lam = 1, step 1.0, seeded by 1000 L + round(1000 kappa), 5000 settling sweeps and
200000 sampled sweeps (A17c.2). Its series are reduced to 20 block means each (montecarlo.block_means), which is what
the jackknife reads, so the record is small. The record also holds a short check chain, L = 8, kappa = 0.70, 3000
sweeps, with its m^2 and m^4 series as exact hexadecimal floats; tests/test_tier17c_phi4_runs.py reruns it, marked slow,
and checks every value bit for bit. The record's code hash is the SHA-256 of the source files it depends on
(phi4.py, phi4_analysis.py, criticality.py, montecarlo.py, ising_exact.py, and this script), so a change to any of them
makes the record stale and the test fails.

Standard library and the engine only.
"""

import argparse
import hashlib
import json
import random
import sys
import subprocess
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT))

from mathematics.spectral.montecarlo import block_means  # noqa: E402
from physics.fields.monte_carlo import phi4, phi4_analysis  # noqa: E402

RECORD = ROOT / "simulation" / "presets" / "runs" / "PHI4_CRITICAL_COUPLING.json"
LAMBDA, STEP = 1.0, 1.0
GRID = (0.62, 0.64, 0.66, 0.68, 0.70, 0.72, 0.74, 0.76)
SETTLE, SWEEPS, BLOCKS, TAU_SAMPLES = 5000, 200000, 20, 100000
CHECK = {"side": 8, "kappa": 0.70, "seed": 8700, "sweeps": 3000, "settle": 500}
CODE_FILES = (
    "physics/fields/monte_carlo/phi4.py",
    "physics/fields/monte_carlo/phi4_analysis.py",
    "physics/fields/monte_carlo/criticality.py",
    "mathematics/spectral/montecarlo.py",
    "physics/thermodynamics/ising_exact.py",
    "tools/bench/phi4_crossing.py",
)


def seed_of(side, kappa):
    return 1000 * side + int(round(kappa * 1000))


def chain(side, kappa, sweeps, settle, seed):
    """One chain, the stream of Python's seeded generator; the whole run is determined by its arguments."""
    return phi4.run_chain(side, kappa, LAMBDA, STEP, sweeps=sweeps, settle=settle,
                          uniforms=random.Random(seed).random, seed=seed)  # fmt: skip


def reduce_run(side, kappa, run):
    """The block means of a chain's series, its tau and its acceptance: what the record keeps."""
    reduced = {"side": side, "kappa": kappa, "seed": run["seed"], "acceptance": run["acceptance"],
               "tau": phi4.integrated_autocorrelation_time(run["absm"][:TAU_SAMPLES])}  # fmt: skip
    for key in ("m", "m2", "m4", "c1", "c2", "f", "absm"):
        reduced[key] = block_means(run[key], BLOCKS)
    return reduced


def job(side, kappa, out):
    """One chain, reduced, written to the file `out` (one subprocess per chain: the chains run side by side)."""
    run = chain(side, kappa, SWEEPS, SETTLE, seed_of(side, kappa))
    Path(out).write_text(json.dumps(reduce_run(side, kappa, run)), encoding="utf-8")


def _run_job(args):
    side, kappa, out = args
    subprocess.run([sys.executable, str(Path(__file__).resolve()), "--job", str(side), str(kappa), out], check=True)
    return f"{side} {kappa:.3f}", json.loads(Path(out).read_text(encoding="utf-8"))


def code_hash():
    digest = hashlib.sha256()
    for name in CODE_FILES:
        digest.update(name.encode("utf-8"))
        digest.update((ROOT / name).read_bytes())
    return digest.hexdigest()


def check_chain():
    run = chain(CHECK["side"], CHECK["kappa"], CHECK["sweeps"], CHECK["settle"], CHECK["seed"])
    return {**CHECK, "m2": [float(v).hex() for v in run["m2"]], "m4": [float(v).hex() for v in run["m4"]]}


def compute(workers):
    scratch = ROOT / ".cache" / "phi4_chains"
    scratch.mkdir(parents=True, exist_ok=True)
    jobs = [(side, k, str(scratch / f"L{side}_k{k:.3f}.json")) for side in phi4_analysis.SIDES for k in GRID]
    with ThreadPoolExecutor(max_workers=workers) as pool:
        runs = dict(pool.map(_run_job, jobs))
    return {"lambda": LAMBDA, "step": STEP, "grid": list(GRID), "sweeps": SWEEPS, "settle": SETTLE,
            "blocks": BLOCKS, "code": code_hash(), "runs": runs, "check": check_chain()}  # fmt: skip


def show(record):
    readings = phi4_analysis.analyse(record)
    for name, row in readings["table"].items():
        print(f"L={row['side']:2d} kappa={row['kappa']:.2f} U4={row['U4']:+.4f} <|m|>={row['absm']:.4f} "
              f"tau={row['tau']:.0f} acc={row['acceptance']:.3f} xi={row['xi']:.2f} +- {row['xi_error']:.2f}")
    for pair, c in readings["crossings"].items():
        print(f"crossing {pair}: kappa_c = {c['kappa_c']:.4f} +- {c['jackknife']:.4f} (jackknife), "
              f"+- {c['error']:.4f} inflated by tau {c['tau']:.0f}")
    print(f"drift {readings['drift']:+.4f}; 1/L extrapolation {readings['extrapolated']:.4f}; "
          f"xi/a = 10 at kappa {readings['reach_kappa']}")


def main():
    parser = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    parser.add_argument("--analyse", action="store_true", help="read the saved record and print its readings")
    parser.add_argument("--workers", type=int, default=8)
    parser.add_argument("--job", nargs=3, metavar=("SIDE", "KAPPA", "OUT"), help=argparse.SUPPRESS)
    args = parser.parse_args()
    if args.job:
        job(int(args.job[0]), float(args.job[1]), args.job[2])
        return
    if args.analyse:
        show(json.loads(RECORD.read_text(encoding="utf-8")))
        return
    record = compute(args.workers)
    RECORD.parent.mkdir(parents=True, exist_ok=True)
    RECORD.write_text(json.dumps(record, indent=1, sort_keys=True) + "\n", encoding="utf-8")
    show(record)
    print(f"wrote {RECORD} with code {record['code'][:12]}")


if __name__ == "__main__":
    main()
