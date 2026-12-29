"""Tier 7's presets: shapes that touch, and the impulses at their contact points.

The spec's four acceptance scenarios: a ball bounces on a floor on the Earth, back to
its height at e = 1 and each time a quarter as high at e = 0.5; a box lands on its
corner and starts to turn; two discs meet off centre; three stacked boxes sink and
tilt, measured as Tier 8's trigger. Each build function calls the Scene's public
methods and nothing else, so its explainer can show the very same code.

The presets the language states are built from their programs, worlds/tier7/KEY.scene (language_spec.md 11.4); the others
still have a build function, each waiting on a mechanism of the compiler (docs/lab/language_cutover.md).
"""

from mathematics.core.quantity import DIMENSIONLESS, METRE, METRE_PER_SECOND, SECOND, decimal  # noqa: F401 (the names the explainers' code takes)
from mathematics.geometry.vector import Vector2  # noqa: F401 (the names the explainers' code takes)
from mathematics.core.quantity import sqrt  # noqa: F401 (the names the explainers' code takes)
from mathematics.core.units_dynamics import KILOGRAM  # noqa: F401 (the names the explainers' code takes)
from physics.gravitation.units import EARTH_GM, EARTH_RADIUS  # noqa: F401 (the names the explainers' code takes)
from physics.rotation import shapes  # noqa: F401 (the names the explainers' code takes)
from simulation.datasets.collisions import COLLISIONS
from simulation.presets.evidence import imbalance, parting_ratio
from simulation.datasets.bounces import BOUNCES, basketball, is_basketball, tennis
from simulation.datasets.galileo import GALILEO
from simulation.presets.bounce_drag import drag_terms, rebound_range
from simulation.presets.preset import Preset  # noqa: F401
from simulation.presets.programs import from_programs
from simulation.presets.tier5_surface import surface_pull_range


def newtons_pendulums_evidence(scene):
    """Each pair's changes of motion beside Newton's 3 inches in 8 feet, and the wool and glass
    pairs' parting ratios beside his 'about 5 to 9' and 'about 15 to 16' (A0.40)."""
    bound = COLLISIONS["Newton's pendulums, the changes of motion unequal by"]
    rows = []
    for row in ("Wool", "Glass", "Hard"):
        found = imbalance(scene, f"{row} A", f"{row} B")
        if found is not None:
            rows.append((f"Newton's third law at a contact, {row.lower()}", found, bound))
    for row, label in (("Wool", "Wool, restitution"), ("Glass", "Glass, restitution")):
        ratio = parting_ratio(scene, f"{row} A", f"{row} B")
        rows.append((f"The law of restitution, {row.lower()}", ratio, COLLISIONS[label]))
    return rows


# --- evidence: what was measured (simulation.data, A0.40) ---------------------------------


def _slope_evidence(scene):
    """Folio 107v: a ball let go on an inclined plane, its distances in equal times. A
    constant acceleration down the slope, g sin theta for a sliding block (a fixed share of
    it for a rolling ball), gives d = 1/2 a t^2, the power 2; a uniform speed gives 1."""
    power = GALILEO["Folio 107v, the power of the time"]
    return [
        ("Constant acceleration down the slope: d as t^2", decimal("2", DIMENSIONLESS), power),
        ("Uniform speed: d as t^1", decimal("1", DIMENSIONLESS), power),
    ]


def _bounce_evidence(*labels):
    """The scene's coefficient of restitution beside real balls dropped on a floor: each bounce
    keeps e of the speed and e^2 of the height, which a ball's own bounce reads as the square
    root of its rebound height over its release height (Allen and Allen, 2024). The balls fell
    through air from 2.05 m, so the epsilon they read lies below the e of a vacuum by up to the
    drag's bound (`bounce_drag`, decisions 9): the prediction is that range, from the bound up to
    e, and each ball's own limits give its bound."""

    def evidence(scene):
        e = scene.restitution
        pull = surface_pull_range()
        terms = {ball: drag_terms(ball, pull) for ball in ("basketball", "tennis")}
        rows = []
        for label in labels:
            ball = "basketball" if is_basketball(label) else "tennis"
            range_ = rebound_range(e, terms[ball])
            ball = ball if ball == "basketball" else "tennis ball"
            theory = (
                f"The scene's floor, e = {e.value:g}: each bounce keeps {e.value**2:g} of its "
                f"height; read from a drop through air, a {ball} reads {range_.lower:.4f} to "
                f"{range_.upper:.4f}"
            )
            rows.append((theory, range_, BOUNCES[label]))
        return rows

    return evidence


KEPT_EVIDENCE = {  # the evidence of the presets built from their programs, found by their key (evidence_kept.found_by)
    "BALL_BOUNCES_BACK": _bounce_evidence(basketball("27.7"), tennis("353")),
    "BALL_BOUNCES_LOWER": _bounce_evidence(basketball("14.7"), basketball("15.7"), tennis("251"), tennis("274")),
    "BALL_BOUNCES_ON_THE_MOON": _bounce_evidence(basketball("14.7"), basketball("15.7"), tennis("251"), tennis("274")),
    "BLOCK_ON_A_FRICTIONLESS_SLOPE": _slope_evidence,
    "NEWTONS_PENDULUMS": newtons_pendulums_evidence,
}

TIER7_PRESETS = from_programs(
    7,
    (
        "BALL_BOUNCES_BACK",
        "BALL_BOUNCES_LOWER",
        "BOX_LANDS_ON_A_CORNER",
        "DISCS_MEET_OFF_CENTRE",
        "THREE_BOX_STACK",
        "NEWTONS_CRADLE",
        "SUPERBALL_IN_A_BOX",
        "DOMINOES_ON_ICE",
        "BALL_BOUNCES_ON_THE_MOON",
        "BLOCK_ON_A_FRICTIONLESS_SLOPE",
        "BALL_OFF_A_WALL",
        "ROD_STRUCK_OFF_CENTRE",
        "CORNER_SENDS_IT_BACK",
        "NEWTONS_PENDULUMS",
        "THREE_RESTITUTIONS",
    ),
)
