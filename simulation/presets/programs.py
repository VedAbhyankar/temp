"""Presets built from their programs (language_spec.md 11.4, M14): the tiers cut over read `worlds/tierT/KEY.scene`."""

from simulation import paths as pe_paths
from simulation.presets.preset import Preset

WORLDS = pe_paths.worlds_dir()


def from_programs(tier, keys):
    """The presets of Tier `tier` with these keys, each built by Preset.from_program from its program, in the order given."""
    return [
        Preset.from_program(WORLDS / f"tier{tier}" / f"{key}.scene") for key in keys
    ]
