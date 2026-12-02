"""Tier 1's presets built at Stop 1 (build sprint t1a): the apex of a vertical throw, the drag preview, Galileo's gun on the tower, the long shot, the diagonal of YBC 7289, and the norms around the circle.

Each is built from its program, worlds/tier1/KEY.scene (Tier 1 is cut over: language_spec.md 11.4). Each carries its
truncated theory's own error (A0.40, docs/guides/data.md). The specs and their sources are
docs/project/stops/stop01_specs.md, section 4. YBC_7289_DIAGONAL's evidence is two lines of its program.
"""

from simulation.presets.programs import from_programs

TIER1_STOP01_PRESETS = from_programs(
    1,
    (
        "VERTICAL_THROW_APEX",
        "AIR_PREVIEW",
        "GALILEOS_CANNON_ON_THE_TOWER",
        "LONG_SHOT",
        "YBC_7289_DIAGONAL",
        "NORMS_AROUND_THE_CIRCLE",
    ),
)
