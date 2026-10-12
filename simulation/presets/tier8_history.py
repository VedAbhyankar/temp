"""Tier 8's history of contact and friction: Euler's slowly tilted plane, Leonardo's quarter,
Amontons's block and hanger, and Atwood's machine.

Each scene is built from the Scene's public calls, and each historical figure comes from
simulation/datasets/friction.py with its source. A string over a pulley is a joint of the engine
(scene.add_pulley, A8.26 to A8.29): Amontons's hanger and Atwood's weights hang on one. Leonardo's
blocks keep their earlier form, a hanger's pull entered as a named force equal to its weight,
m_w |g| at the block's place: the tension of a string whose hanger is at rest, exact while the
block holds, and the sliding block's tension overstated by m_w a. A plane tilted
slowly is not yet a turning body, so the block starts at rest on a plane already at the angle
past slip that a slow tilt reaches first. Derivations: docs/tier_notes/tier8.md, "Euler's
slowly tilted plane" and "Leonardo's quarter".
"""

from engine.tier0_kinematics_scalar.quantity import (
    DIMENSIONLESS,
    METRE,
    METRE_PER_SECOND,
    SECOND,
    decimal,
    sqrt,
)
from engine.tier1_vectors import angles
from engine.tier1_vectors.vector import Vector2
from engine.tier2_dynamics.units import KILOGRAM
from engine.tier6_rotation import shapes
from simulation.datasets.friction import FRICTION, PITENIS_ROWS
from simulation.datasets.galileo import (
    FOLIO_116V_LANDINGS,
    GALILEO,
    HEIGHTS_116V,
    PUNTO,
    TABLE_116V,
)
from simulation.presets.preset import Preset

STILL = Vector2(0.0 * METRE_PER_SECOND, 0.0 * METRE_PER_SECOND)
ONE, NONE = decimal("1", DIMENSIONLESS), decimal("0", DIMENSIONLESS)
ALONG = Vector2(ONE, NONE)  # the x axis's unit vector, the string's direction

STEEL_STATIC = "Mild steel on mild steel, dry, static"
STEEL_SLIDING = "Mild steel on mild steel, dry, sliding"
EULER_TILT = "37"  # degrees: past atan 0.745 = 36.69, the top of 0.74 as printed
EULER_LANES = ((0, "Steel", STEEL_SLIDING), (3, "Euler's no", STEEL_STATIC))

QUARTER = "Leonardo c. 1497-1515, sliding friction over weight"
BUBINGA = "2.075"  # kg: Pitenis and others' sullied Bubinga block with its tackle
LEONARDO_BLOCKS = (
    # name, centre x (m), width, height (m), hanging mass (kg)
    ("Flat, 0.50 kg", "-2", "0.2", "0.1", "0.50"),
    ("Flat, 0.60 kg", "0", "0.2", "0.1", "0.60"),
    ("On end, 0.60 kg", "2", "0.1", "0.2", "0.60"),
)


def _ground(scene):
    scene.set_axes(2)
    scene.set_step_size(decimal("0.001", SECOND))
    scene.set_planet("earth")
    scene.set_collisions("contact")
    scene.set_restitution(decimal("0", DIMENSIONLESS))


def eulers_slowly_tilted_plane(scene):
    """Two 1 kg steel blocks at rest on two steel planes at 37 degrees, past the angle of slip
    atan 0.74 = 36.50 degrees and past atan 0.745 = 36.69, the top of 0.74 as printed: one
    with the handbook's sliding 0.57, one whose sliding coefficient equals its static 0.74,
    the world Euler argued against."""
    _ground(scene)
    tilt = angles.degrees(decimal(EULER_TILT, DIMENSIONLESS))
    across = Vector2(-angles.sin(tilt), angles.cos(tilt))  # each plane's outward normal
    for lane, name, sliding in EULER_LANES:
        offset = Vector2(decimal(str(lane), METRE), 0.0 * METRE)
        plane = scene.add_static_body(
            f"{name} plane",
            x=offset,
            shape=shapes.Box(decimal("4", METRE), decimal("1", METRE)),
            orientation=tilt,
        )
        block = scene.add_rigid_body(
            f"{name} block",
            x=offset + decimal("0.55", METRE) * across,
            v=STILL,
            mass=decimal("1", KILOGRAM),
            shape=shapes.Box(decimal("0.2", METRE), decimal("0.1", METRE)),
            orientation=tilt,
        )
        surface = f"steel, {name.lower()}"
        scene.set_surface(plane.id, surface)
        scene.set_surface(block.id, surface)
        scene.set_friction(surface, surface, FRICTION[STEEL_STATIC], FRICTION[sliding])
    scene.stop_at_time(decimal("0.9", SECOND))


def _euler_evidence(scene):
    """The world Euler argued against, one coefficient for rest and sliding, set beside the
    handbook's sliding steel. The handbook prints no uncertainty, so the verdict is
    undecided (A0.40); the run's brisk start is Euler's evidence, read in the explainer."""
    return [("One coefficient for rest and sliding, mu_k = mu_s",
             FRICTION[STEEL_STATIC].value, FRICTION[STEEL_SLIDING])]  # fmt: skip


def leonardos_quarter(scene):
    """Three 2.075 kg wooden blocks on a level table with Leonardo's quarter for both
    coefficients, each pulled along the table by a hanger's weight: 0.50 kg holds the flat
    block, 0.60 kg drags it, and 0.60 kg drags the same block stood on end, on half the
    length of face, with the same acceleration."""
    _ground(scene)
    table = scene.add_static_body(
        "Table",
        x=Vector2(0.0 * METRE, decimal("-0.5", METRE)),
        shape=shapes.Box(decimal("8", METRE), decimal("1", METRE)),
    )
    scene.set_surface(table.id, "wood")
    scene.set_friction("wood", "wood", FRICTION[QUARTER], FRICTION[QUARTER])
    for name, x, wide, high, hanging in LEONARDO_BLOCKS:
        place = Vector2(decimal(x, METRE), decimal(high, METRE) * decimal("0.5", DIMENSIONLESS))
        block = scene.add_rigid_body(
            name,
            x=place,
            v=STILL,
            mass=decimal(BUBINGA, KILOGRAM),
            shape=shapes.Box(decimal(wide, METRE), decimal(high, METRE)),
        )
        scene.set_surface(block.id, "wood")
        pull = decimal(hanging, KILOGRAM) * scene.field_at(place).magnitude()
        scene.set_force(block.id, "the hanger's weight", pull * ALONG)
    scene.stop_at_time(decimal("0.6", SECOND))


def _leonardo_evidence(scene):
    """Leonardo's quarter beside each of Pitenis and others' measured coefficients (A0.40),
    and beside Hutchings's lubricated case."""
    quarter = FRICTION[QUARTER].value
    rows = [("Leonardo: friction a quarter of the weight", quarter, FRICTION[label])
            for label, _, _ in PITENIS_ROWS]  # fmt: skip
    rows.append(("Leonardo: friction a quarter of the weight", quarter,
                 FRICTION["Maple on steel, greased with pork tallow, static"]))  # fmt: skip
    return rows


ATWOOD_R = decimal("0.05", METRE)  # the wheel's radius: an illustrative 5 cm (not Atwood's)
ATWOOD_RIM = decimal("0.02", METRE)  # each weight a disc of 2 cm radius, clear of the wheel
ATWOOD_HEAVY = decimal("0.51", KILOGRAM)  # the rider's 10 g on one side
ATWOOD_LIGHT = decimal("0.50", KILOGRAM)
BRASS = decimal("8500", KILOGRAM / METRE**3)  # brass's density, a handbook value
ATWOOD_WHEEL = BRASS * decimal("3.14159265", DIMENSIONLESS) * ATWOOD_R * ATWOOD_R * decimal("0.01", METRE)


def atwoods_machine(scene):
    """Atwood's machine, illustrative figures, a massive wheel (A8.27): a 0.51 kg weight and a
    0.50 kg weight on a string over a 5 cm brass wheel of 1 cm thickness, its mass 0.668 kg, its
    moment of inertia M R^2 / 2 (a disc). Their legs hang straight below the tangent points at
    x = -R and +R, so the weights fall without swinging. Each weight is a rigid disc whose
    centre sits on the string's leg."""
    scene.set_axes(2)
    scene.set_step_size(decimal("0.001", SECOND))
    scene.set_planet("earth")
    height = decimal("-1.0", METRE)
    heavy = scene.add_rigid_body(
        "Heavy weight",
        x=Vector2(-ATWOOD_R, height),
        v=STILL,
        mass=ATWOOD_HEAVY,
        shape=shapes.Disc(ATWOOD_RIM),
    )
    light = scene.add_rigid_body(
        "Light weight",
        x=Vector2(ATWOOD_R, height),
        v=STILL,
        mass=ATWOOD_LIGHT,
        shape=shapes.Disc(ATWOOD_RIM),
    )
    scene.add_pulley(
        "String",
        heavy.id,
        Vector2(-ATWOOD_R, height),
        light.id,
        Vector2(ATWOOD_R, height),
        Vector2(0.0 * METRE, 0.0 * METRE),
        ATWOOD_R,
        wheel_mass=ATWOOD_WHEEL,
    )
    scene.set_position_correction("projection")
    scene.stop_at_time(decimal("2", SECOND))


AMONTONS_WHEEL_RADIUS = decimal("0.05", METRE)  # the wheel by the table's edge
AMONTONS_WEIGHT_RIM = decimal("0.02", METRE)  # the hanging weight, a disc of 2 cm radius


def amontons_string_and_weight(scene, width="0.2", weight="0.34", stop="1"):
    """Amontons's block and hanger (A8.26, A8.27 with no wheel mass): a 1 kg block of `width` m
    by 0.1 m on a table, its right face at x = -0.2 m, pulled by a string along y = 0.05 m over
    a wheel of radius 5 cm at (0.05, 0.05) m to a hanging weight of `weight` kg beside the table's
    edge. The table is greased iron, the pair's friction his third for both coefficients. The
    string's first leg leaves the block horizontally and meets the wheel's tangent point; the
    model takes it for the leg's direction, with the wheel's arc absorbed in the length."""
    width = decimal(width, METRE)
    weight = decimal(weight, KILOGRAM)
    scene.set_axes(2)
    scene.set_step_size(decimal("0.001", SECOND))
    scene.set_planet("earth")
    scene.set_collisions("contact")
    scene.set_restitution(decimal("0", DIMENSIONLESS))
    third = FRICTION["Amontons 1699, greased metals and wood, friction over load"]
    table = scene.add_static_body(
        "Table",
        x=Vector2(decimal("-1", METRE), decimal("-0.5", METRE)),
        shape=shapes.Box(decimal("2", METRE), decimal("1", METRE)),
    )
    block = scene.add_rigid_body(
        "Block",
        x=Vector2(decimal("-0.2", METRE) - width / 2, decimal("0.05", METRE)),
        v=STILL,
        mass=decimal("1", KILOGRAM),
        shape=shapes.Box(width, decimal("0.1", METRE)),
    )
    hanger = scene.add_rigid_body(
        "Hanger",
        x=Vector2(decimal("0.1", METRE), decimal("-0.45", METRE)),
        v=STILL,
        mass=weight,
        shape=shapes.Disc(AMONTONS_WEIGHT_RIM),
    )
    scene.add_pulley(
        "String",
        block.id,
        Vector2(decimal("-0.2", METRE), decimal("0.05", METRE)),
        hanger.id,
        Vector2(decimal("0.1", METRE), decimal("-0.45", METRE)),
        Vector2(decimal("0.05", METRE), decimal("0.05", METRE)),
        AMONTONS_WHEEL_RADIUS,
    )
    scene.set_surface(table.id, "greased iron")
    scene.set_surface(block.id, "greased iron")
    scene.set_friction("greased iron", "greased iron", third, third)
    scene.set_position_correction("projection")
    scene.stop_at_time(decimal(stop, SECOND))


FOLIO_RADIUS = "0.01"  # m: the ball's radius, chosen; the folio gives none
FOLIO_LANE = "3"  # m between one lane's table edge and the next
FOLIO_SLIDING = "16"  # m: the first sliding lane's table edge
FOLIO_BACK = "0.02"  # m: each ball starts this far back from its table's edge
FOLIO_STEP = "0.0002"  # s: the edge and the landing each fall within a step, v dt = 0.8 punti
STEEL = "mild steel"  # chosen, as the race's; the folio names no materials


def _folio_lane(scene, edge, height, name, rolls):
    """One lane of folio 116v: a table whose right edge stands at x = edge and whose top lies
    H = 828 punti above the floor, and a 1 cm ball on it 2 cm back from the edge, moving
    right at the speed the ramp's drop h gives at its foot.

    Rolling, the drop gives (1/2) m v^2 + (1/2) I omega^2 = m g h with I = (2/5) m R^2 and
    omega = v / R, so v^2 = (10/7) g h, and the ball turns at omega = -v / R. Sliding without
    turning, as a block would, v^2 = 2 g h. g is the planet's pull at the ball's start."""
    top = decimal(TABLE_116V, DIMENSIONLESS) * PUNTO
    radius = decimal(FOLIO_RADIUS, METRE)
    half = decimal("0.5", DIMENSIONLESS)
    table = scene.add_static_body(
        f"Table, {name}",
        x=Vector2(edge - half * decimal("1", METRE), half * top),
        shape=shapes.Box(decimal("1", METRE), top),
    )
    place = Vector2(edge - decimal(FOLIO_BACK, METRE), top + radius)
    g = scene.field_at(place).magnitude()
    drop = decimal(height, DIMENSIONLESS) * PUNTO
    share = decimal("10", DIMENSIONLESS) / 7 if rolls else decimal("2", DIMENSIONLESS)
    speed = sqrt(share * g * drop)
    ball = scene.add_rigid_body(
        name,
        x=place,
        v=Vector2(speed, 0.0 * METRE_PER_SECOND),
        mass=decimal("1", KILOGRAM),
        shape=shapes.Ball(radius),
        omega=(-1.0 * speed / radius) if rolls else None,
    )
    if rolls:  # A8.16: the sliding ball has no surface, so its pairs are frictionless
        scene.set_surface(table.id, STEEL)
        scene.set_surface(ball.id, STEEL)
    return ball


def galileos_folio_116v(scene, heights=HEIGHTS_116V):
    """Folio 116v: a ball let go from five heights on a ramp, 300 to 1000 punti, reaches a
    level shelf, runs off the table's edge 828 punti above the floor and lands. Each ball
    starts on the shelf at the ramp's foot speed, v = sqrt(10 g h / 7) for a ball that rolls
    without slipping; the kink from the ramp to the shelf is not modelled. Five more balls
    slide without turning from the same heights, at v = sqrt(2 g h), the 5/7 left out.
    heights: the drops in punti, the folio's five unless a test asks for fewer."""
    _ground(scene)
    scene.set_step_size(decimal(FOLIO_STEP, SECOND))
    floor = scene.add_static_body(
        "Floor",
        x=Vector2(decimal("15", METRE), decimal("-0.5", METRE)),
        shape=shapes.Box(decimal("34", METRE), decimal("1", METRE)),
    )
    scene.set_surface(floor.id, STEEL)
    scene.set_friction(STEEL, STEEL, FRICTION["Mild steel on mild steel, dry, static"],
                       FRICTION["Mild steel on mild steel, dry, sliding"])  # fmt: skip
    for k, height in enumerate(heights):
        lane = decimal(str(k), DIMENSIONLESS) * decimal(FOLIO_LANE, METRE)
        _folio_lane(scene, lane, height, f"Rolls from {height}", True)
        _folio_lane(scene, decimal(FOLIO_SLIDING, METRE) + lane, height,
                    f"Slides from {height}", False)  # fmt: skip
    scene.stop_at_time(decimal("0.45", SECOND))


def folio_landing(height, rolls=True):
    """The landing distance from the table's foot, in punti, for a drop h onto the shelf:
    the ball leaves the edge at once with v (A8.25) and falls H in t = sqrt(2 H / g), so

        d = v t = sqrt(20 h H / 7) rolling,  sqrt(4 h H) sliding,

    with neither g nor the punto's length left in it."""
    h = decimal(height, DIMENSIONLESS)
    top = decimal(TABLE_116V, DIMENSIONLESS)
    share = decimal("20", DIMENSIONLESS) / 7 if rolls else decimal("4", DIMENSIONLESS)
    return sqrt(share * h * top)


def _folio_evidence(scene):
    """Each closed-form landing beside Galileo's distance, its sigma from the scatter about
    d = c h^(1/2) (A0.40, DATA.md, rule 3): the rolling ball's and the sliding ball's; and the
    power of the height, 1/2 in both, beside the power fitted to the folio."""
    rows = []
    for height, landing in zip(HEIGHTS_116V, FOLIO_116V_LANDINGS):
        rows.append((f"Rolls from {height} punti: d = sqrt(20 h H / 7)", folio_landing(height),
                     landing))  # fmt: skip
    for height, landing in zip(HEIGHTS_116V, FOLIO_116V_LANDINGS):
        rows.append((f"Slides from {height} punti: d = sqrt(4 h H)", folio_landing(height, False),
                     landing))  # fmt: skip
    rows.append(("Energy kept: d as h^(1/2)", decimal("0.5", DIMENSIONLESS),
                 GALILEO["Folio 116v, the power of the height"]))  # fmt: skip
    return rows


TIER8_HISTORY_PRESETS = [
    Preset(
        "AMONTONS_STRING_AND_WEIGHT",
        "Amontons's block and hanger, his third",
        "Amontons's law of 1699 (he pulled with springs) in the classroom form: a 1 kg block on "
        "a table, pulled by a string over a wheel by a hanging weight. Greased iron, his one third: the hanger of 0.33333 kg starts the block, whatever "
        "the contact's width; 0.34 kg slides it at 0.0489 m/s² under the sliding pair's third.",
        amontons_string_and_weight,
        focus="Block",
        view="plane",
        tier=8,
        evidence=None,
        shows=("forces",),
    ),
    Preset(
        "ATWOODS_MACHINE",
        "Atwood's machine, illustrative figures",
        "Atwood, 1784: a 0.51 kg weight and a 0.50 kg weight on a string over a 5 cm brass wheel "
        "(0.668 kg). Illustrative figures, not Atwood's, which are not yet traced: the run's "
        "acceleration 0.0731 m/s² against a = g (m_1 - m_2) / (m_1 + m_2 + I/R²).",
        atwoods_machine,
        focus="Heavy weight",
        view="plane",
        tier=8,
        evidence=None,
        shows=("forces",),
    ),
    Preset(
        "EULERS_SLOWLY_TILTED_PLANE",
        "Euler's slowly tilted plane",
        "Euler, 1748: a block on a plane tilted slowly starts off briskly, so sliding friction is "
        "below rest's. At 37°, just past atan 0.74, steel sliding at 0.57 runs 1.44 m/s², "
        "0.582 m in 0.9 s, and Euler's descent gives back μ_k = 0.570 ± 0.011; with 0.74 for "
        "both it creeps at 0.106 m/s².",
        eulers_slowly_tilted_plane,
        focus="Steel block",
        view="plane",
        tier=8,
        evidence=_euler_evidence,
        shows=("forces",),
    ),
    Preset(
        "LEONARDOS_QUARTER",
        "Leonardo's quarter, on his table",
        "Leonardo, c. 1497: a block of 4 is drawn by 1. On a table with his quarter, 0.50 kg "
        "hung from a 2.075 kg block holds it, 0.60 kg drags it at 0.385 m/s², flat or on end. "
        "Rebuilt in 2014, the quarter fits rough, hand-sullied wood (0.25 ± 0.03) and fails "
        "clean wood (0.72 ± 0.04, 11.8σ).",
        leonardos_quarter,
        focus="Flat, 0.60 kg",
        view="plane",
        tier=8,
        evidence=_leonardo_evidence,
        shows=("forces",),
    ),
]

TIER8_HISTORY_PRESETS.append(
    Preset(
        "GALILEOS_FOLIO_116V",
        "Galileo's folio 116v, off the table",
        "Galileo, c. 1608: a ball let go from 300 to 1000 punti up a ramp runs off a table "
        "828 punti high and lands 800 to 1500 punti out. Rolling, v^2 = 10 g h / 7, the runs "
        "land within 1.2 to 3.8 sigma of his distances; a ball that slid would land 14 to 17 "
        "sigma beyond them.",
        galileos_folio_116v,
        focus="Rolls from 828",
        view="plane",
        tier=8,
        evidence=_folio_evidence,
        shows=("velocity",),
    )
)

__all__ = ["TIER8_HISTORY_PRESETS", "folio_landing"]
