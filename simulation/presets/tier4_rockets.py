"""Tier 4's rockets: bodies that shed mass (A4.13 to A4.15).

Tsiolkovsky's 1903 rockets, a two-stage rocket beside one stage, a rocket in free space
beside one climbing against the Earth's pull, and Goddard's first liquid-fuelled flight of
16 March 1926. Each is built from its program, worlds/tier4/KEY.scene (language_spec.md 11.4).
"""

from mathematics.core.quantity import METRE, Quantity
from simulation.datasets.goddard import GODDARD_1926 as GODDARD
from simulation.presets.programs import from_programs



def _highest(scene, body):
    """The body's greatest height in the run, a range: the highest sample, widened by the
    most a stretch of constant acceleration a_y can rise between two samples h apart,
    |a_y| h^2 / 2, a_y at most g + T / m = 9.83 + 117 / 3.8 < 41 m/s^2 here."""
    trace = scene.trace(body.id)
    heights, radii = trace.column("x", 1), trace.radii("x", 1)
    top = max(range(len(heights)), key=heights.__getitem__)
    between = 41.0 * scene.step_size.value**2 / 2.0
    return Quantity(heights[top], METRE, radii[top] + between)


def _goddard_evidence(scene):
    """Each rocket's height and range beside the diary's 41 ft and 184 ft. The diary prints
    no uncertainty, so each verdict is undecided (A0.40); the run's figures are the scene's
    once it has flown its 2.5 s, before which there are none."""
    if scene.time.value < 2.5 - 1e-9:
        return []
    height = GODDARD["Goddard 1926: the height it rose, 41 ft"]
    reach = GODDARD["Goddard 1926: the distance it went, 184 ft"]
    rows = []
    for body in scene.objects():
        start = body.start[0].components[0]
        rows.append((f"{body.name}: its highest point", _highest(scene, body), height))
        rows.append((f"{body.name}: its distance at 2.5 s", body.particle.x.components[0] - start,
                     reach))  # fmt: skip
    return rows


TIER4_ROCKET_PRESETS = from_programs(
    4,
    (
        "TSIOLKOVSKY_1903",
        "TWO_STAGES",
        "GRAVITY_LOSS",
        "GODDARD_1926",
    ),
)
