"""Tier 17c's abelian Higgs presets (slice 27): the open Wilson line at beta = 0 against its closed form, the kappa sweep at
beta = 1 (the line's decay length, the plaquette channel's cosh rate, against the tree level), and Elitzur's zero on the
ensemble.

The figures come from the saved record simulation/presets/runs/HIGGS_LINE_AND_PLAQUETTE.json, made by
tools/higgs_runs.py from engine.tier17c_lattice.higgs. The Scene has no view of the scalar yet, so each build only sets
the stop; the explainers carry the runs' figures.
"""

import json
from pathlib import Path

from engine.tier0_kinematics_scalar.quantity import DIMENSIONLESS, SECOND, Quantity, decimal
from engine.tier0_kinematics_scalar.records import Measurement, Source
from simulation.presets.preset import Preset

RECORD = Path(__file__).resolve().parent.parent / "runs" / "HIGGS_LINE_AND_PLAQUETTE.json"
CITATION = "this run: tools/higgs_runs.py, 6000 sweeps after 1000 settling on 8 by 8 (engine.tier17c_lattice.higgs)"


def _record():
    return json.loads(RECORD.read_text(encoding="utf-8"))


def _dimensionless(value):
    return Quantity(value, DIMENSIONLESS)


def _build_stop(scene):
    scene.stop_at_time(decimal("1e-9", SECOND))


def beta_zero_line(scene):
    _build_stop(scene)


def kappa_sweep(scene):
    _build_stop(scene)


def elitzur_zero(scene):
    _build_stop(scene)


def _beta_zero_evidence(scene):
    """The open line at beta = 0 at kappa = 1, distance by distance, beside (I_1(kappa)/I_0(kappa))^r (exact)."""
    block = next(b for b in _record()["beta_zero"] if b["kappa"] == 1.0)
    rows = []
    for row in block["rows"]:
        closed = 0.5 * (row["closed_lower"] + row["closed_upper"])
        measured = Measurement(
            f"Open Wilson line at beta = 0, kappa = 1, distance {row['r']}",
            _dimensionless(row["mean"]), _dimensionless(row["error"]),
            Source(CITATION, where=f"seed {block['seed']}, the chain's standard error"),
            basis="jackknife-free estimate, autocorrelation time of the run (A12.62)")  # fmt: skip
        rows.append(("(I_1(kappa)/I_0(kappa))^r, exact at beta = 0 (A17c.11)", _dimensionless(closed), measured))
    return rows


def _sweep_evidence(scene):
    """The kappa sweep at beta = 1: the open line's decay length and the plaquette channel's cosh rate, each beside the
    tree-level sqrt(kappa/beta), with the refusal where a fit has no weight (A17c.11)."""
    rows = []
    for row in _record()["sweep"]:
        line = row["line_decay_length"]
        if "xi" in line:
            measured = Measurement(
                f"Decay length of the open Wilson line, kappa = {row['kappa']}, in sites",
                _dimensionless(line["xi"]), _dimensionless(line["error"]),
                Source(CITATION, where="weighted least squares of ln C against r, seed " + str(row["seed"])),
                basis="fit's standard error; the pure exponential assumed (A17c.11)")  # fmt: skip
            rows.append(("Tree level sqrt(kappa/beta): a leading order, and a quantity other than the line's (A17c.11)",
                         _dimensionless(row["tree_level_mass"]), measured))
        mass = row["plaquette_mass"]
        if "mass" in mass:
            measured = Measurement(
                f"Plaquette channel's cosh rate, kappa = {row['kappa']}, lattice units",
                _dimensionless(mass["mass"]), _dimensionless(mass["error"]),
                Source(CITATION, where="A cosh(m (r - L/2)) on the torus, distances 1 to 4"),
                basis="chi-squared within 1 of the minimum (A17c.11)")  # fmt: skip
            rows.append(("Tree level sqrt(kappa/beta), beside the plaquette channel's rate (not its identity)",
                         _dimensionless(row["tree_level_mass"]), measured))
    return rows


def _elitzur_evidence(scene):
    """Elitzur's zero at kappa = 1.5: the single-flip chain tests the ensemble; the orbit-move chain holds by
    construction (A17c.10)."""
    rows = []
    for block in _record()["elitzur"]:
        label = ("single flips only: the ensemble's test" if not block["orbit_moves"]
                 else "orbit moves: zero by construction, and no test")
        measured = Measurement(
            f"Re phi at one site, kappa = 1.5, {label}",
            _dimensionless(block["phase"]["mean"]), _dimensionless(block["phase"]["error"]),
            Source(CITATION, where=f"seed {block['seed']}"),
            basis="the chain's standard error (A12.62)")  # fmt: skip
        rows.append(("Elitzur's zero: the gauge-variant one-point function is zero (A17c.10)",
                     _dimensionless(0.0), measured))
    return rows


def _preset(key, name, description, build, focus, evidence):
    return Preset(key, name, description, build, focus=focus, view="systems", tier="17c",
                  evidence=evidence)  # fmt: skip


TIER17C_HIGGS_PRESETS = [
    _preset(
        "HIGGS_LINE_AT_BETA_ZERO",
        "The open Wilson line with no plaquettes",
        "A scalar hopping on independent links, at beta = 0: the gauge-invariant line between two scalars, its "
        "correlator against the exact (I_1/I_0)^r, the chain's values beside it.",
        beta_zero_line,
        "8 x 8 at beta = 0",
        _beta_zero_evidence,
    ),
    _preset(
        "HIGGS_KAPPA_SWEEP",
        "How the hop changes the decay lengths",
        "The hop strength kappa at beta = 1 on 8 by 8: the decay length of the open line, the plaquette channel's rate, "
        "each beside the tree-level sqrt(kappa/beta), which is a leading order and not either of them.",
        kappa_sweep,
        "8 x 8 at beta = 1",
        _sweep_evidence,
    ),
    _preset(
        "HIGGS_ELITZUR_ZERO",
        "Elitzur's zero on the ensemble",
        "The gauge-variant one-point function of the scalar, at kappa = 1.5 on 8 by 8: its ensemble average with single "
        "flips, and the orbit-move chain's average, which is zero by construction.",
        elitzur_zero,
        "8 x 8 at kappa = 1.5",
        _elitzur_evidence,
    ),
]
