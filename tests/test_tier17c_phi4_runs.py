"""Tier 17c.2: the saved phi^4 runs are the runs of the code now in the repository, and rerun bit for bit.

The record simulation/presets/runs/PHI4_CRITICAL_COUPLING.json holds 24 chains as block means, a check chain as exact
hexadecimal floats, and the SHA-256 of the code that made it (tools/bench/phi4_crossing.py). The fast tests read the record
and its readings; the slow tests rerun the check chain and one full chain, and compare every value bit for bit.
"""

import importlib.util
import json
import math
from pathlib import Path

import pytest

from physics.fields.monte_carlo import phi4_analysis

ROOT = Path(__file__).resolve().parents[1]
RECORD = ROOT / "simulation" / "presets" / "runs" / "PHI4_CRITICAL_COUPLING.json"
SCRIPT = ROOT / "tools" / "bench" / "phi4_crossing.py"


def _script():
    spec = importlib.util.spec_from_file_location("phi4_crossing", SCRIPT)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


@pytest.fixture(scope="module")
def record():
    return json.loads(RECORD.read_text(encoding="utf-8"))


def test_the_record_holds_every_chain_of_the_three_sizes(record):
    script = _script()
    keys = {f"{side} {k:.3f}" for side in phi4_analysis.SIDES for k in script.GRID}
    assert set(record["runs"]) == keys
    for run in record["runs"].values():
        assert len(run["m2"]) == record["blocks"] == len(run["m4"]) == len(run["c1"]) == len(run["c2"])
        assert 0.0 < run["acceptance"] <= 1.0


def test_the_record_was_made_by_the_code_now_in_the_repository(record):
    # A change to any file the record depends on makes it stale: rerun tools/bench/phi4_crossing.py, then this passes again.
    assert record["code"] == _script().code_hash()


def test_the_readings_of_the_record_are_the_crossings_and_their_errors(record):
    readings = phi4_analysis.analyse(record)
    for pair, found in readings["crossings"].items():
        assert 0.62 < found["kappa_c"] < 0.76, pair
        assert found["error"] >= found["jackknife"] > 0.0, pair  # the inflation never lowers the error
    assert readings["drift"] == pytest.approx(
        readings["crossings"][(16, 32)]["kappa_c"] - readings["crossings"][(8, 16)]["kappa_c"], abs=1e-12)


def test_the_saved_check_chain_is_the_chain_the_record_names(record):
    check = record["check"]
    assert check["side"] == 8 and check["seed"] == 8700 and len(check["m2"]) == check["sweeps"]


@pytest.mark.slow
def test_the_check_chain_reruns_bit_for_bit(record):
    script = _script()
    check = record["check"]
    run = script.chain(check["side"], check["kappa"], check["sweeps"], check["settle"], check["seed"])
    assert [float(v).hex() for v in run["m2"]] == check["m2"]
    assert [float(v).hex() for v in run["m4"]] == check["m4"]


@pytest.mark.slow
def test_one_full_chain_reruns_bit_for_bit(record):
    script = _script()
    side, kappa = 8, 0.62
    run = script.chain(side, kappa, script.SWEEPS, script.SETTLE, script.seed_of(side, kappa))
    reduced = script.reduce_run(side, kappa, run)
    stored = record["runs"][f"{side} {kappa:.3f}"]
    for key in ("m", "m2", "m4", "c1", "c2", "f", "absm"):  # m and F too, the series the correlation length reads
        assert [float(v).hex() for v in reduced[key]] == [float(v).hex() for v in stored[key]], key
    assert reduced["tau"] == stored["tau"] and reduced["acceptance"] == stored["acceptance"]
    assert math.isfinite(reduced["tau"])
