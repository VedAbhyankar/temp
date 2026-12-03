"""Tier 4's presets: scenes for every kind of collision and impulse Tier 4 can
model. Bodies with a mass are given a radius, which says only whether two of
them touch; the scene collides them elastically or makes them stick, or lets
them pass through each other; a named force acting for a time gives a body an
impulse. Momentum is read from each run, and nothing in a step uses it: the
scene logs each contact with its momentum and kinetic energy before and after. Each is built from its program, worlds/tier4/KEY.scene (language_spec.md 11.4); the explainers still show
the same scene as calls of the Scene.
"""

from simulation.datasets.collisions import COLLISIONS
from simulation.presets.evidence import restitution, third_law_evidence
from simulation.presets.programs import from_programs


def _huygens_evidence(scene):
    """Each pair's changes of motion beside Newton's pendulums, the law of Huygens and Wren
    keeping them equal and opposite (A0.40)."""
    rows = []
    for row in ("Equal", "Boat", "Inverse", "Heavy at rest"):
        kept = third_law_evidence(f"{row} A", f"{row} B", f"Huygens and Wren, {row.lower()}")
        rows += kept(scene)
    return rows


# --- evidence: what was measured (simulation.data, A0.40) ---------------------------------


def _collision_evidence(first, second):
    """Momentum kept, beside Newton's pendulums; and the collision law's ratio of restitution,
    beside the ratio Newton measured for glass (elastic) or wool (sticking): both laws lie
    outside his ratios, which he printed as 'about', so that comparison is undecided."""
    kept = third_law_evidence(first, second, "Momentum kept in the collision")

    def evidence(scene):
        elastic = scene.collision_kind == "elastic"
        theory = "Hard bodies, Huygens and Wren: e = 1" if elastic else "Bodies that stick: e = 0"
        ratio = COLLISIONS["Glass, restitution" if elastic else "Wool, restitution"]
        return kept(scene) + [(theory, restitution(scene, first, second), ratio)]

    return evidence


TIER4_PRESETS = from_programs(
    4,
    (
        "STOP_SHOT",
        "PASSING_THROUGH",
        "GLIDERS_EXCHANGE",
        "BOWLING",
        "TENNIS_AND_BASKETBALL",
        "GLIDERS_STICK",
        "REAR_END",
        "TACKLE",
        "CROSSROADS",
        "CUT_SHOT",
        "GLANCING_PUCKS",
        "COLLISION_IN_SPACE",
        "ROW_OF_BALLS",
        "AIR_TABLE",
        "SLED_PUSH",
        "PUCK_STRUCK_SIDEWAYS",
        "GLIDERS_PUSHED_APART",
        "THROWN_AT_EACH_OTHER",
        "HUYGENS_AND_WREN",
        "ROBINS_PENDULUM",
    ),
)
