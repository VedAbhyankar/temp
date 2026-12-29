"""Tier 11c's presets: each builds, and each explainer has every section."""

import pytest

from simulation.observables import readings
from simulation.presets.tier11c import TIER11C_PRESETS
from simulation.presets.tier11c_look_back import TIER11C_LOOK_BACK_PRESETS
from simulation.scene import Scene

SECTIONS = ("### The question", "### The calculator's answer", "### In the scene",
            "### Look", "### What it shows", "### Try", "### Build it yourself")  # fmt: skip


@pytest.mark.parametrize("preset", TIER11C_PRESETS + TIER11C_LOOK_BACK_PRESETS, ids=lambda p: p.key)
def test_each_preset_builds_and_its_explainer_has_every_section(preset):
    preset.build(Scene())
    assert all(section in preset.explainer for section in SECTIONS)


def test_the_gravity_look_back_sets_each_pull_beside_the_two_limits_on_its_speed():
    preset = next(p for p in TIER11C_LOOK_BACK_PRESETS if p.key == "GRAVITY_AT_LIGHT_SPEED")
    rows = readings.evidence(Scene(), preset)
    verdicts = {row["theory"]: row["verdict"] for row in rows}
    assert verdicts == {
        "Newton's pull, at once": "allowed",
        "A pull to the retarded place, at c (a what if)": "excluded",
        "General relativity's waves, at c": "allowed",
    }
    assert all(row["statistical"] and row["basis"] == "upper limit" for row in rows)
    assert all("read in" in row["where"] for row in rows)  # each read in its own source


def test_the_limits_carry_their_stated_confidence_and_run_preset_prints_no_sigma_for_them(capsys):
    import sys
    from pathlib import Path

    sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "tools"))
    import run_preset

    preset = next(p for p in TIER11C_LOOK_BACK_PRESETS if p.key == "GRAVITY_AT_LIGHT_SPEED")
    rows = readings.evidence(Scene(), preset)
    assert rows[0]["confidence"] == ""  # Laplace states none
    assert "90% credible interval" in rows[2]["confidence"]  # A0.40: the source's own words
    run_preset.main(["GRAVITY_AT_LIGHT_SPEED"])
    lines = [x for x in capsys.readouterr().out.splitlines() if "evidence:" in x]
    assert len(lines) == 3 and not any("sigma" in x for x in lines)  # a bound has no sigma
    assert all("upper limit" in x and "of the limit" in x for x in lines)


def test_retarded_news_reads_the_distance_the_far_field_falls_with():
    import math

    preset = next(p for p in TIER11C_LOOK_BACK_PRESETS if p.key == "RETARDED_NEWS")
    scene = Scene()
    preset.build(scene)
    rows = scene.moving_fields.retarded_distances(3.4e-9)  # A11.43: from the place the news left
    _, _, tr, R = next(row for row in rows if row[:2] == ("mover", "watcher"))
    assert tr.lower <= 6.4359e-11 * (1 + 1e-5) and tr.upper >= 6.4359e-11 * (1 - 1e-5)
    assert R.lower > 1.0 and R.upper < 1.000000003  # the explainer's r; the two stand 1.00377 m apart now
    assert math.isclose(R.value, 299792458.0 * (3.4e-9 - tr.value), rel_tol=1e-12)  # R = c (t - t_r)
