"""Presets built from their programs (language_spec.md 11.4, M14): the tiers cut over read `worlds/tierT/KEY.scene`."""

from pathlib import Path

from simulation.presets.preset import Preset

WORLDS = Path(__file__).resolve().parents[2] / "worlds"


def from_programs(tier, keys):
    """The presets of Tier `tier` with these keys, each built by Preset.from_program from its program, in the order given."""
    return [
        Preset.from_program(WORLDS / f"tier{tier}" / f"{key}.scene") for key in keys
    ]
