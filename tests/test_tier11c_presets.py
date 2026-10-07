"""Tier 11c's presets: each builds, and each explainer has every section."""

import pytest

from simulation import readings
from simulation.presets.tier11c import TIER11C_PRESETS
from simulation.presets.tier11c_look_back import TIER11C_LOOK_BACK_PRESETS
from simulation.scene import Scene

SECTIONS = ("**The question.**", "**The calculator's answer.**", "**In the scene.**",
            "**Look.**", "**What it shows.**", "**Try.**", "**Build it yourself.**")  # fmt: skip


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
    assert all("read" in row["where"] for row in rows)  # each says its paper is still to read
