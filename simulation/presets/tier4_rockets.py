"""Tier 4's rockets: bodies that shed mass (A4.13 to A4.15).

Tsiolkovsky's 1903 rockets, a two-stage rocket beside one stage, a rocket in free space
beside one climbing against the Earth's pull, and Goddard's first liquid-fuelled flight of
16 March 1926. Each build function calls the Scene's public methods and nothing else.
"""

from engine.tier0_kinematics_scalar.quantity import (
    DIMENSIONLESS,
    METRE,
    METRE_PER_SECOND,
    SECOND,
    Quantity,
    decimal,
)
from engine.tier1_vectors.vector import Vector2
from engine.tier2_dynamics.units import KILOGRAM, NEWTON
from simulation.datasets.goddard import GODDARD_1926 as GODDARD
from simulation.presets.preset import Preset

FLOW = KILOGRAM / SECOND
RATE = DIMENSIONLESS / SECOND
REST = Vector2(0.0 * METRE_PER_SECOND, 0.0 * METRE_PER_SECOND)
ALONG_X = Vector2(decimal("1", DIMENSIONLESS), 0.0 * DIMENSIONLESS)
UP = Vector2(0.0 * DIMENSIONLESS, decimal("1", DIMENSIONLESS))


def tsiolkovsky_1903(scene):
    scene.set_axes(2)
    scene.set_step_size(decimal("0.0005", SECOND))
    for row, propellant in enumerate(("1", "2", "5", "10")):
        rocket = scene.add_rocket(
            f"M1/M = {propellant}",
            x=Vector2(0.0 * METRE, decimal(str(-2 * row), METRE)),
            v=REST,
            payload=decimal("1", KILOGRAM),
            direction=ALONG_X,
        )
        flow = decimal(propellant, KILOGRAM) / decimal("2", SECOND)
        scene.add_stage(
            rocket.id,
            dry_mass=0.0 * KILOGRAM,
            propellant=decimal(propellant, KILOGRAM),
            flow=flow,
            exhaust_speed=decimal("5700", METRE_PER_SECOND),
        )
    scene.stop_at_time(decimal("2", SECOND))


def two_stages(scene):
    scene.set_axes(2)
    scene.set_step_size(decimal("0.05", SECOND))
    single = scene.add_rocket(
        "One stage",
        x=Vector2(0.0 * METRE, 0.0 * METRE),
        v=REST,
        payload=decimal("1000", KILOGRAM),
        direction=ALONG_X,
    )
    scene.add_stage(
        single.id,
        dry_mass=decimal("900", KILOGRAM),
        propellant=decimal("9000", KILOGRAM),
        flow=decimal("90", FLOW),
        exhaust_speed=decimal("3000", METRE_PER_SECOND),
    )
    double = scene.add_rocket(
        "Two stages",
        x=Vector2(0.0 * METRE, decimal("-20000", METRE)),
        v=REST,
        payload=decimal("1000", KILOGRAM),
        direction=ALONG_X,
    )
    scene.add_stage(
        double.id,
        dry_mass=decimal("720", KILOGRAM),
        propellant=decimal("7200", KILOGRAM),
        flow=decimal("90", FLOW),
        exhaust_speed=decimal("3000", METRE_PER_SECOND),
    )
    scene.add_stage(
        double.id,
        dry_mass=decimal("180", KILOGRAM),
        propellant=decimal("1800", KILOGRAM),
        flow=decimal("90", FLOW),
        exhaust_speed=decimal("3000", METRE_PER_SECOND),
    )
    scene.stop_at_time(decimal("100", SECOND))


def gravity_loss(scene):
    scene.set_axes(2)
    scene.set_step_size(decimal("0.05", SECOND))
    scene.set_planet("earth")
    free = scene.add_rocket(
        "In free space",
        x=Vector2(decimal("-1000", METRE), 0.0 * METRE),
        v=REST,
        payload=decimal("300", KILOGRAM),
        direction=UP,
    )
    scene.unregister("planet", free.id)
    climbing = scene.add_rocket(
        "Against the Earth's pull",
        x=Vector2(decimal("1000", METRE), 0.0 * METRE),
        v=REST,
        payload=decimal("300", KILOGRAM),
        direction=UP,
    )
    for rocket in (free, climbing):
        scene.add_stage(
            rocket.id,
            dry_mass=0.0 * KILOGRAM,
            propellant=decimal("700", KILOGRAM),
            flow=decimal("10", FLOW),
            exhaust_speed=decimal("2500", METRE_PER_SECOND),
        )
    scene.stop_at_time(decimal("70", SECOND))


def goddard_1926(scene):
    scene.set_axes(2)
    scene.set_step_size(decimal("0.002", SECOND))
    scene.set_planet("earth")
    for name, thrust, x in (("40 N, the estimate", "40", "-10"), ("117 N, the record", "117", "0")):
        rocket = scene.add_rocket(
            name,
            x=Vector2(decimal(x, METRE), 0.0 * METRE),
            v=REST,
            payload=decimal("3.5", KILOGRAM),
            direction=UP,
        )
        flow = decimal("0.1", FLOW)
        scene.add_stage(
            rocket.id,
            dry_mass=0.0 * KILOGRAM,
            propellant=decimal("0.573", KILOGRAM),
            flow=flow,
            exhaust_speed=decimal(thrust, NEWTON) / flow,
        )
        scene.set_thrust_turning(
            rocket.id, decimal("1.6304", DIMENSIONLESS), decimal("-1.4184", RATE)
        )
    scene.stop_at_time(decimal("2.5", SECOND))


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


TIER4_ROCKET_PRESETS = [
    Preset(
        "TSIOLKOVSKY_1903",
        "Tsiolkovsky's rockets of 1903",
        "Four rockets of 1 kg with 1, 2, 5 and 10 kg of propellant, exhaust at 5 700 m/s as "
        "Tsiolkovsky reckoned for hydrogen and oxygen: each ends at 5 700 ln(1 + M1/M) m/s, his "
        "formula, the run's bracket holding it.",
        tsiolkovsky_1903,
        focus="M1/M = 1",
        view="plane",
        tier=4,
        shows=("velocity", "forces"),
    ),
    Preset(
        "TWO_STAGES",
        "Two stages against one",
        "The same 9 000 kg of propellant and 900 kg of structure lift 1 000 kg: in one stage to "
        "5 241 m/s, in two, the first's 720 kg dropped at its burnout, to 6 020 m/s.",
        two_stages,
        focus="Two stages",
        view="plane",
        tier=4,
        shows=("velocity", "forces"),
    ),
    Preset(
        "GRAVITY_LOSS",
        "Gravity loss",
        "Two rockets burn 700 of their 1 000 kg in 70 s at 2 500 m/s: in free space one gains "
        "3 010 m/s; climbing from the ground the other loses about g t = 687 m/s of it to the "
        "Earth's pull, a little less as the pull weakens with height.",
        gravity_loss,
        focus="Against the Earth's pull",
        view="plane",
        tier=4,
        shows=("velocity", "forces"),
    ),
    Preset(
        "GODDARD_1926",
        "Goddard's first liquid-fuelled flight",
        "Auburn, 16 March 1926: 41 ft up, 184 ft away, in 2.5 s. A 40 N engine, the estimate "
        "usually quoted, cannot fly it; the record asks for about 117 N and a thrust that turns "
        "over, drag left out.",
        goddard_1926,
        focus="117 N, the record",
        view="plane",
        tier=4,
        shows=("velocity", "forces"),
        evidence=_goddard_evidence,
    ),
]
