"""Tier 1, Pass 1 sprint P15: every preset key named in the families table of docs/notes/tier_notes/tier1.md is a preset that
loads and runs (the checkable result of the sprint; each slot is a key or "missing", and the keys are checked here).
"""

import re
from pathlib import Path

from simulation import presets

NOTES = Path(__file__).resolve().parents[1] / "docs/notes/tier_notes/tier1.md"


def _family_keys():
    text = NOTES.read_text(encoding="utf-8")
    section = text[text.index("### Every topic and its family"):]
    section = section[: section.index("### Re-openings")]
    return sorted(set(re.findall(r"`([A-Z][A-Z0-9_]+)`", section)))


def test_every_key_in_the_families_table_is_a_preset_that_loads_and_runs():
    registry = {preset.key: preset for preset in presets.ALL}
    keys = _family_keys()
    assert len(keys) >= 15
    for key in keys:
        assert key in registry, f"{key} is named in the families table but is no preset"
        scene = presets.load(registry[key])
        assert scene.run(), f"{key} never reached its stop"
