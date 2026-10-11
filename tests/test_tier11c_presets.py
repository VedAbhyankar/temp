"""Tier 11c's presets: each builds, and each explainer has every section."""

import pytest

from simulation.presets.tier11c import TIER11C_PRESETS
from simulation.scene import Scene

SECTIONS = ("**The question.**", "**The calculator's answer.**", "**In the scene.**",
            "**Look.**", "**What it shows.**", "**Try.**", "**Build it yourself.**")  # fmt: skip


@pytest.mark.parametrize("preset", TIER11C_PRESETS, ids=lambda p: p.key)
def test_each_preset_builds_and_its_explainer_has_every_section(preset):
    preset.build(Scene())
    assert all(section in preset.explainer for section in SECTIONS)
