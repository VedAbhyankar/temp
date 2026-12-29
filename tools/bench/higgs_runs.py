"""The abelian Higgs slice's runs (slice 27, A17c.8 to A17c.12), saved with the hash of the code that made them.

    python tools/bench/higgs_runs.py            run everything (8 by 8 torus, 6000 sweeps after 1000 settling, a few
                                          minutes) and write simulation/presets/runs/HIGGS_LINE_AND_PLAQUETTE.json
    python tools/bench/higgs_runs.py --analyse  read the saved record and print its tables (no chains run)

The record holds: the beta = 0 check of the open Wilson line against (I_1/I_0)^r at kappa 0.5, 1 and 2; the kappa sweep
at beta = 1 (the open line's decay length, the plaquette and hop connected correlators at distances 1 to 4, the plaquette
channel's cosh rate); Elitzur's rows (the single-flip chain and the orbit-move chain at kappa 1.5); the gauge check's
value; and a check chain, a 4 by 4 torus at beta 1 and kappa 1, whose series are exact hexadecimal floats. The test
tests/test_tier17c_higgs_runs.py reruns the check chain bit for bit and compares the code hash.

Every chain is physics.fields.lattice.higgs.run, seeded by the stream of Python's seeded generator; the seeds are in
the record. The code hash is the SHA-256 of the source files the record depends on (CODE_FILES below), so a change to
any of them makes the record stale. Standard library and the engine only.
"""

import argparse
import hashlib
import json
import math
import random
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT))

from mathematics.spectral.montecarlo import separation  # noqa: E402
from physics.fields.lattice import higgs  # noqa: E402
from physics.fields.lattice import u1_lattice as u1  # noqa: E402

RECORD = ROOT / "simulation" / "presets" / "runs" / "HIGGS_LINE_AND_PLAQUETTE.json"
CODE_FILES = (
    "physics/fields/lattice/higgs.py",
    "physics/fields/lattice/u1_lattice.py",
    "mathematics/special/bessel_i.py",
    "mathematics/spectral/montecarlo.py",
    "tools/bench/higgs_runs.py",
)
SIDE, BETA, EPS_LINK, EPS_PHASE, RMAX = 8, 1.0, 1.2, 0.9, 4
SWEEPS, SETTLE = 6000, 1000
KAPPAS = (0.25, 0.5, 1.0, 1.5, 2.0, 3.0)
BETA_ZERO_KAPPAS = (0.5, 1.0, 2.0)
CHECK = {"side": 4, "beta": 1.0, "kappa": 1.0, "eps_link": 1.2, "eps_phase": 0.9, "sweeps": 200,
         "settle": 50, "seed": 4242, "rmax": 2}  # fmt: skip


def code_hash():
    """The SHA-256 over the code files the record depends on, each named before its bytes."""
    digest = hashlib.sha256()
    for name in CODE_FILES:
        digest.update(name.encode("utf-8") + b"\0")
        digest.update((ROOT / name).read_bytes())
    return digest.hexdigest()


def _seed(tag):
    return 1000 + sum(ord(c) for c in tag)


def _est(e):
    return {"mean": e.mean, "error": e.error}


def _attempt(function, series):
    try:
        return function(series)
    except ValueError as refusal:
        return {"refused": str(refusal)}


def compute():
    record = {"code_hash": code_hash(), "settings": {
        "side": SIDE, "beta": BETA, "eps_link": EPS_LINK, "eps_phase": EPS_PHASE, "sweeps": SWEEPS,
        "settle": SETTLE, "rmax": RMAX, "kappas": list(KAPPAS), "beta_zero_kappas": list(BETA_ZERO_KAPPAS)}}
    beta_zero = []
    for kappa in BETA_ZERO_KAPPAS:
        seed = _seed(f"beta0 {kappa}")
        series = higgs.run(SIDE, 0.0, kappa, EPS_LINK, EPS_PHASE, SWEEPS, SETTLE,
                           random.Random(seed).random, seed=seed, rmax=RMAX)  # fmt: skip
        rows = []
        for r in range(1, RMAX + 1):
            found = higgs.line_estimate(series, r)
            closed = higgs.beta_zero_line(kappa, r)
            rows.append({"r": r, **_est(found), "closed_lower": closed.lower, "closed_upper": closed.upper,
                         "separation": separation(found, closed.lower, closed.upper)})  # fmt: skip
        beta_zero.append({"kappa": kappa, "seed": seed, "rows": rows,
                          "acceptance_link": sum(series["acceptance_link"]) / SWEEPS})  # fmt: skip
    record["beta_zero"] = beta_zero
    sweep = []
    for kappa in KAPPAS:
        seed = _seed(f"sweep {kappa}")
        series = higgs.run(SIDE, BETA, kappa, EPS_LINK, EPS_PHASE, SWEEPS, SETTLE,
                           random.Random(seed).random, seed=seed, rmax=RMAX, orbit_moves=True)  # fmt: skip
        row = {"kappa": kappa, "seed": seed,
               "line": [{"r": r, **_est(higgs.line_estimate(series, r))} for r in range(1, RMAX + 1)],
               "plaquette": [{"r": r, **_est(higgs.plaquette_correlator_estimate(series, r))} for r in range(1, RMAX + 1)],  # fmt: skip
               "hop": [{"r": r, **_est(higgs.hop_correlator_estimate(series, r))} for r in range(1, RMAX + 1)],
               "line_decay_length": _attempt(higgs.line_decay_length, series),
               "plaquette_mass": _attempt(higgs.plaquette_mass, series),
               "tree_level_mass": higgs.tree_level_mass_in_lattice_units(kappa, BETA),
               "acceptance_link": sum(series["acceptance_link"]) / SWEEPS,
               "acceptance_phase": sum(series["acceptance_phase"]) / SWEEPS}  # fmt: skip
        sweep.append(row)
    record["sweep"] = sweep
    elitzur = []
    for orbit in (False, True):
        seed = _seed(f"elitzur {orbit}")
        series = higgs.run(SIDE, BETA, 1.5, EPS_LINK, EPS_PHASE, SWEEPS, SETTLE, random.Random(seed).random,
                           seed=seed, rmax=RMAX, orbit_moves=orbit)  # fmt: skip
        elitzur.append({"orbit_moves": orbit, "seed": seed, "phase": _est(higgs.phase_estimate(series)),
                        "hop": _est(higgs.hop_estimate(series))})  # fmt: skip
    record["elitzur"] = elitzur
    rng = random.Random(5)
    links = u1.random_links(SIDE, rng.random)
    phases = higgs.random_phases(SIDE, rng.random)
    alpha = [rng.uniform(-math.pi, math.pi) for _ in range(SIDE * SIDE)]
    before = higgs.action(links, phases, SIDE, BETA, 1.3)
    moved_links, moved_phases = higgs.gauge_transform(links, phases, SIDE, alpha)
    after = higgs.action(moved_links, moved_phases, SIDE, BETA, 1.3)
    record["gauge"] = {"seed": 5, "action_before": before, "action_after": after,
                       "change": abs(after - before)}  # fmt: skip
    check = higgs.run(CHECK["side"], CHECK["beta"], CHECK["kappa"], CHECK["eps_link"], CHECK["eps_phase"],
                      CHECK["sweeps"], CHECK["settle"], random.Random(CHECK["seed"]).random,
                      seed=CHECK["seed"], rmax=CHECK["rmax"])  # fmt: skip
    record["check"] = dict(CHECK, plaquette_hex=[float.hex(v) for v in check["plaquette"]],
                           line_hex=[float.hex(v) for sample in check["line"] for v in sample])  # fmt: skip
    return record


def analyse(record):
    print(f"code hash {record['code_hash']}")
    print("beta = 0 (open line against (I_1/I_0)^r):")
    for block in record["beta_zero"]:
        for row in block["rows"]:
            print(f"  kappa {block['kappa']}  r {row['r']}  C = {row['mean']:.5f} +- {row['error']:.5f}"
                  f"  closed [{row['closed_lower']:.5f}, {row['closed_upper']:.5f}]  sep {row['separation']:.2f}")
    print("beta = 1 sweep (gauge-invariant; orbit moves on):")
    for row in record["sweep"]:
        line = row["line_decay_length"]
        xi = f"{line['xi']:.3f} +- {line['error']:.3f}" if "xi" in line else "refused"
        mass = row["plaquette_mass"]
        rate = f"{mass['mass']:.3f} +- {mass['error']:.3f}" if "mass" in mass else "refused"
        print(f"  kappa {row['kappa']}: line decay length {xi}; plaquette cosh rate {rate};"
              f" tree sqrt(kappa/beta) {row['tree_level_mass']:.3f}")
        for label in ("line", "plaquette", "hop"):
            cells = ", ".join(f"{c['mean']:+.4f} ({c['error']:.4f})" for c in row[label])
            print(f"    {label:9s} r = 1..{RECORD_R}: {cells}")
    print("Elitzur (kappa 1.5):")
    for block in record["elitzur"]:
        p, h = block["phase"], block["hop"]
        print(f"  orbit moves {block['orbit_moves']}: <Re phi> = {p['mean']:+.4f} +- {p['error']:.4f};"
              f" <Re phi* U phi> = {h['mean']:.4f} +- {h['error']:.4f}")
    print(f"gauge invariance: |S' - S| = {record['gauge']['change']:.3e}")


RECORD_R = RMAX


def main():
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--analyse", action="store_true")
    args = parser.parse_args()
    if args.analyse:
        analyse(json.loads(RECORD.read_text(encoding="utf-8")))
        return
    record = compute()
    RECORD.parent.mkdir(parents=True, exist_ok=True)
    RECORD.write_text(json.dumps(record, indent=1) + "\n", encoding="utf-8")
    analyse(record)


if __name__ == "__main__":
    main()
