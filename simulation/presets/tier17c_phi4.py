"""Tier 17c.2's presets: phi^4 theory in 1+1 dimensions on the lattice, a field taking every real value, at lam = 1.

The figures come from the saved record simulation/presets/runs/PHI4_CRITICAL_COUPLING.json, made by
tools/phi4_crossing.py from engine.tier17c_lattice.phi4 and read by engine.tier17c_lattice.phi4_analysis. The Scene
has no view of a real field yet, so each build only sets the stop; the explainers carry the runs' figures.
"""

import json
from pathlib import Path

from engine.tier0_kinematics_scalar.quantity import DIMENSIONLESS, SECOND, Quantity, decimal
from engine.tier0_kinematics_scalar.records import Measurement, Source
from engine.tier17c_lattice import phi4, phi4_analysis
from simulation.presets.preset import Preset

RECORD = Path(__file__).resolve().parent.parent / "runs" / "PHI4_CRITICAL_COUPLING.json"
CITATION = "this run: tools/phi4_crossing.py, 200000 sweeps per chain (engine.tier17c_lattice.phi4)"
CRITERION = 10.0  # A17c.7: xi_2/a >= 10, read where xi_2 is below side/4


def _readings():
    return phi4_analysis.analyse(json.loads(RECORD.read_text(encoding="utf-8")))


def _dimensionless(value):
    return Quantity(value, DIMENSIONLESS)


def _build_stop(scene):
    scene.stop_at_time(decimal("1e-9", SECOND))


def critical_coupling(scene):
    _build_stop(scene)


def correlation_length(scene):
    _build_stop(scene)


def _critical_coupling_evidence(scene):
    """The Binder crossings of the saved runs at lam = 1, beside the Ising limit's K_c (a reference: lam -> infinity)."""
    readings = _readings()
    rows = []
    for pair in phi4_analysis.PAIRS:
        found = readings["crossings"][pair]
        measured = Measurement(
            f"Binder crossing of {pair[0]} and {pair[1]} a side, kappa_c at lam = 1",
            _dimensionless(found["kappa_c"]), _dimensionless(found["error"]),
            Source(CITATION, where=f"20 blocks, tau up to {found['tau']:.0f} sweeps"),
            basis="jackknife over 20 blocks, inflated by sqrt(1 + 2 tau/b)")  # fmt: skip
        rows.append(("Ising limit (lam -> infinity): kappa_c = (1/2) ln(1 + sqrt 2), Onsager",
                     _dimensionless(phi4.ISING_KAPPA_CRITICAL), measured))
    extrapolated = Measurement(
        "1/L extrapolation of the two crossings, kappa_c at lam = 1",
        _dimensionless(readings["extrapolated"]), _dimensionless(abs(readings["drift"])),
        Source(CITATION, where="the drift between the two pairs as the error"),
        basis="model error: the finite-size drift between the pairs (nu = 1)")  # fmt: skip
    rows.append(("Ising limit (lam -> infinity): kappa_c = (1/2) ln(1 + sqrt 2), Onsager",
                 _dimensionless(phi4.ISING_KAPPA_CRITICAL), extrapolated))
    return rows


def _correlation_evidence(scene):
    """The second-moment correlation length xi_2 in lattice units on the largest size, at two kappa, beside A17c.7's
    criterion: xi_2 / a >= 10, read where xi_2 is below side / 4."""
    readings = _readings()
    rows = []
    for kappa in (0.66, 0.68):  # the disordered side and the crossing: above 0.69 the 32-site chain stays in one vacuum
        row = readings["table"][phi4_analysis._key(32, kappa)]
        measured = Measurement(
            f"xi_2 / a of a 32 x 32 lattice at kappa = {kappa:.2f}, lam = 1",
            _dimensionless(row["xi"]), _dimensionless(row["xi_error"]),
            Source(CITATION, where="xi_2 from the second moment of the connected correlator, 20 blocks"),
            basis="jackknife over 20 blocks")  # fmt: skip
        rows.append(("A17c.7's criterion: xi_2 / a >= 10, read below side / 4 (O(a^2) error (a/xi)^2 below 1 per cent)",
                     _dimensionless(CRITERION), measured))
    return rows


def _preset(key, name, description, build, focus, evidence):
    return Preset(key, name, description, build, focus=focus, view="systems", tier="17c",
                  evidence=evidence)  # fmt: skip


TIER17C_PHI4_PRESETS = [
    _preset(
        "PHI4_CRITICAL_COUPLING",
        "The critical coupling of phi^4 in 1+1 dimensions",
        "A real field in a double well at lam = 1, on lattices of 8, 16 and 32 sites a side: the Binder crossings of "
        "the saved Monte Carlo runs, with their jackknife errors inflated for autocorrelation, and the drift between them.",
        critical_coupling,
        "32 x 32 at lam = 1",
        _critical_coupling_evidence,
    ),
    _preset(
        "PHI4_CORRELATION_LENGTH",
        "Where the lattice spacing stops being small",
        "The second-moment correlation length xi_2 in lattice units, from the saved runs, against the criterion "
        "xi_2 / a >= 10 of the continuum passage, which is approached as kappa goes to kappa_c, where xi_2 grows.",
        correlation_length,
        "32 x 32 at lam = 1",
        _correlation_evidence,
    ),
]
