"""The saved record of the abelian Higgs slice (slice 27): simulation/presets/runs/HIGGS_LINE_AND_PLAQUETTE.json, made by
tools/bench/higgs_runs.py. The check chain in the record is rerun here and must reproduce every value bit for bit, and the
record's code hash must be the hash of the code as it stands (a change to the code makes the record stale)."""

import json
import random
import sys
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[1]
RECORD = ROOT / "simulation" / "presets" / "runs" / "HIGGS_LINE_AND_PLAQUETTE.json"
sys.path.insert(0, str(ROOT / "tools"))

from physics.fields.lattice import higgs  # noqa: E402


@pytest.mark.slow
def test_the_saved_check_chain_reruns_bit_for_bit_and_the_record_code_hash_is_current():
    import higgs_runs

    record = json.loads(RECORD.read_text(encoding="utf-8"))
    assert record["code_hash"] == higgs_runs.code_hash(), "the record is stale: the code it was made from changed"
    check = record["check"]
    series = higgs.run(check["side"], check["beta"], check["kappa"], check["eps_link"], check["eps_phase"],
                       check["sweeps"], check["settle"], random.Random(check["seed"]).random,
                       seed=check["seed"], rmax=check["rmax"])  # fmt: skip
    assert [float.hex(v) for v in series["plaquette"]] == check["plaquette_hex"]
    assert [float.hex(v) for sample in series["line"] for v in sample] == check["line_hex"]


def test_the_record_holds_the_beta_zero_check_inside_three_standard_errors():
    record = json.loads(RECORD.read_text(encoding="utf-8"))
    for block in record["beta_zero"]:
        for row in block["rows"]:
            assert row["separation"] <= 3.0, (block["kappa"], row["r"])  # A17c.11
