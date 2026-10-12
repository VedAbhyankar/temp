"""Tier 8's presets: friction that grips and lets go, a stack with a memory, a joint that holds.

The spec's acceptance scenarios: a block holds on a slope below its angle of slip and
slides above it; three stacked boxes rest, and without memory sink. Beside them the
history (Amontons's greased third), the everyday (a speed skate on ice, from measured
skates) and a wacky world whose surfaces grip twice as hard as they press. Each build
function calls the Scene's public methods and nothing else, so its explainer can show
the very same code.
"""

from engine.tier0_kinematics_scalar.quantity import (
    DIMENSIONLESS,
    METRE,
    METRE_PER_SECOND,
    SECOND,
    decimal,
)
from engine.tier1_vectors import angles
from engine.tier1_vectors.vector import Vector2
from engine.tier2_dynamics.units import KILOGRAM, NEWTON
from engine.tier6_rotation import shapes
from simulation.datasets.friction import FRICTION
from simulation.presets.preset import Preset

STILL = Vector2(0.0 * METRE_PER_SECOND, 0.0 * METRE_PER_SECOND)


def _block_on_a_slope(scene, degrees, surface, static, kinetic, stop="0.2"):
    """A 1 kg block, 0.2 m by 0.1 m, set at rest on a static slope tilted `degrees`."""
    scene.set_axes(2)
    scene.set_step_size(decimal("0.001", SECOND))
    scene.set_planet("earth")
    scene.set_collisions("contact")
    scene.set_restitution(decimal("0", DIMENSIONLESS))
    tilt = angles.degrees(decimal(degrees, DIMENSIONLESS))
    across = Vector2(-angles.sin(tilt), angles.cos(tilt))  # the slope's outward normal
    slope = scene.add_static_body(
        "Slope",
        x=Vector2(0.0 * METRE, 0.0 * METRE),
        shape=shapes.Box(decimal("4", METRE), decimal("1", METRE)),
        orientation=tilt,
    )
    block = scene.add_rigid_body(
        "Block",
        x=decimal("0.55", METRE) * across,
        v=STILL,
        mass=decimal("1", KILOGRAM),
        shape=shapes.Box(decimal("0.2", METRE), decimal("0.1", METRE)),
        orientation=tilt,
    )
    scene.set_surface(slope.id, surface)
    scene.set_surface(block.id, surface)
    scene.set_friction(surface, surface, static, kinetic)
    scene.stop_at_time(decimal(stop, SECOND))


def block_holds_on_a_slope(scene):
    _block_on_a_slope(
        scene,
        "30",
        "mild steel",
        FRICTION["Mild steel on mild steel, dry, static"],
        FRICTION["Mild steel on mild steel, dry, sliding"],
    )


def block_slides_down_a_slope(scene):
    _block_on_a_slope(
        scene,
        "40",
        "mild steel",
        FRICTION["Mild steel on mild steel, dry, static"],
        FRICTION["Mild steel on mild steel, dry, sliding"],
    )


def amontons_greased_third(scene):
    third = FRICTION["Amontons 1699, greased metals and wood, friction over load"]
    _block_on_a_slope(scene, "30", "greased iron", third, third)


def skate_on_an_icy_slope(scene):
    _block_on_a_slope(
        scene,
        "30",
        "ice and steel",
        FRICTION["Speed skate on ice, straights"],
        FRICTION["Speed skate on ice, straights"],
    )


def a_world_that_grips_twice(scene):
    _block_on_a_slope(
        scene, "60", "sticky", decimal("2", DIMENSIONLESS), decimal("1.5", DIMENSIONLESS)
    )


def _stack(scene, memory):
    scene.set_axes(2)
    scene.set_step_size(decimal("0.001", SECOND))
    scene.set_planet("earth")
    scene.set_collisions("contact")
    scene.set_restitution(decimal("0", DIMENSIONLESS))
    scene.set_solver("tier 8")
    scene.set_warm_starting(memory)
    scene.add_static_body(
        "Floor",
        x=Vector2(0.0 * METRE, decimal("-0.5", METRE)),
        shape=shapes.Box(decimal("4", METRE), decimal("1", METRE)),
    )
    for name, height in (("Box 1", "0.1"), ("Box 2", "0.3"), ("Box 3", "0.5")):
        scene.add_rigid_body(
            name,
            x=Vector2(0.0 * METRE, decimal(height, METRE)),
            v=STILL,
            mass=decimal("1", KILOGRAM),
            shape=shapes.Box(decimal("0.4", METRE), decimal("0.2", METRE)),
        )
    scene.stop_at_time(decimal("1" if memory else "0.2", SECOND))


def stack_rests(scene):
    _stack(scene, True)


def stack_without_memory(scene):
    _stack(scene, False)


def friction_that_pushes(scene):
    """A0.43, A8.3 bent: a block shoved along a flat floor whose sliding friction pushes."""
    scene.set_axes(2)
    scene.set_step_size(decimal("0.001", SECOND))
    scene.set_planet("earth")
    scene.set_collisions("contact")
    scene.set_restitution(decimal("0", DIMENSIONLESS))
    scene.bend("A8.3", "friction that pushes")
    floor = scene.add_static_body(
        "Floor",
        x=Vector2(0.0 * METRE, decimal("-0.5", METRE)),
        shape=shapes.Box(decimal("8", METRE), decimal("1", METRE)),
    )
    block = scene.add_rigid_body(
        "Block",
        x=Vector2(decimal("-3", METRE), decimal("0.05", METRE)),
        v=Vector2(decimal("1", METRE_PER_SECOND), 0.0 * METRE_PER_SECOND),
        mass=decimal("1", KILOGRAM),
        shape=shapes.Box(decimal("0.2", METRE), decimal("0.1", METRE)),
    )
    scene.set_surface(floor.id, "pushing")
    scene.set_surface(block.id, "pushing")
    scene.set_friction(
        "pushing", "pushing", decimal("0.3", DIMENSIONLESS), decimal("-0.2", DIMENSIONLESS)
    )
    scene.stop_at_time(decimal("1", SECOND))


def static_below_kinetic(scene):
    """A0.43, A8.3 bent: a block on a 40 degree slope whose sliding grips harder than rest."""
    scene.bend("A8.3", "static below kinetic")
    _block_on_a_slope(
        scene, "40", "inverted", decimal("0.7", DIMENSIONLESS), decimal("0.9", DIMENSIONLESS)
    )


def chain_of_joints(scene):
    """Five 0.2 kg discs hung one below another on distance joints from a fixed pin (A8.10)."""
    scene.set_axes(2)
    scene.set_step_size(decimal("0.001", SECOND))
    scene.set_planet("earth")
    above, above_place = None, None
    for n in range(1, 6):
        place = Vector2(0.0 * METRE, decimal(f"-{2 * n}", METRE) * decimal("0.1", DIMENSIONLESS))
        link = scene.add_rigid_body(
            f"Link {n}",
            x=place,
            v=STILL,
            mass=decimal("0.2", KILOGRAM),
            shape=shapes.Disc(decimal("0.04", METRE)),
        )
        if above is None:
            scene.add_distance_joint(
                "Joint 1", link.id, place, anchor_second=Vector2(0.0 * METRE, 0.0 * METRE)
            )
        else:
            scene.add_distance_joint(f"Joint {n}", link.id, place, above.id, above_place)
        above, above_place = link, place
    scene.set_position_correction("projection")
    scene.stop_at_time(decimal("0.5", SECOND))


def stack_of_ten(scene):
    """Ten 1 kg boxes stacked on a floor, remembered (A8.6)."""
    scene.set_axes(2)
    scene.set_step_size(decimal("0.001", SECOND))
    scene.set_planet("earth")
    scene.set_collisions("contact")
    scene.set_restitution(decimal("0", DIMENSIONLESS))
    scene.set_solver("tier 8")
    scene.set_warm_starting(True)
    scene.set_iterations(30)
    scene.add_static_body(
        "Floor",
        x=Vector2(0.0 * METRE, decimal("-0.5", METRE)),
        shape=shapes.Box(decimal("4", METRE), decimal("1", METRE)),
    )
    for n in range(1, 11):
        scene.add_rigid_body(
            f"Box {n}",
            x=Vector2(0.0 * METRE, decimal(f"{2 * n - 1}", METRE) * decimal("0.1", DIMENSIONLESS)),
            v=STILL,
            mass=decimal("1", KILOGRAM),
            shape=shapes.Box(decimal("0.4", METRE), decimal("0.2", METRE)),
        )
    scene.stop_at_time(decimal("0.03", SECOND))


def rolling_race(scene):
    """A steel ball, disc and ring, 1 kg and 0.1 m each, set at rest side by side on three
    lanes of one 30 degree steel ramp, 100 m long; each rolls at g sin 30 / (1 + k)."""
    scene.set_axes(2)
    scene.set_step_size(decimal("0.001", SECOND))
    scene.set_planet("earth")
    scene.set_collisions("contact")
    scene.set_restitution(decimal("0", DIMENSIONLESS))
    tilt = angles.degrees(decimal("30", DIMENSIONLESS))
    across = Vector2(-angles.sin(tilt), angles.cos(tilt))  # the ramp's outward normal
    up = Vector2(angles.cos(tilt), angles.sin(tilt))  # up the ramp
    steel = "mild steel"
    scene.set_friction(steel, steel, FRICTION["Mild steel on mild steel, dry, static"],
                       FRICTION["Mild steel on mild steel, dry, sliding"])  # fmt: skip
    lanes = (("Ball", shapes.Ball, "0"), ("Disc", shapes.Disc, "2"), ("Ring", shapes.Ring, "4"))
    for name, shape, lane in lanes:
        offset = decimal(lane, METRE) * across
        ramp = scene.add_static_body(
            f"Lane of the {name.lower()}",
            x=offset,
            shape=shapes.Box(decimal("100", METRE), decimal("1", METRE)),
            orientation=tilt,
        )
        roller = scene.add_rigid_body(
            name,
            x=offset + decimal("0.6", METRE) * across + decimal("45", METRE) * up,
            v=STILL,
            mass=decimal("1", KILOGRAM),
            shape=shape(decimal("0.1", METRE)),
        )
        scene.set_surface(ramp.id, steel)
        scene.set_surface(roller.id, steel)
    scene.stop_at_time(decimal("5", SECOND))


def _ladder(scene, degrees, stop):
    """A 10 kg ladder 3 m long and 0.05 m thick, its foot on a mild steel floor (D8.8), its top
    on a frictionless wall, leaning at `degrees` to the floor."""
    scene.set_axes(2)
    scene.set_step_size(decimal("0.001", SECOND))
    scene.set_planet("earth")
    scene.set_collisions("contact")
    scene.set_restitution(decimal("0", DIMENSIONLESS))
    tilt = angles.degrees(decimal(degrees, DIMENSIONLESS))
    half, thick = decimal("1.5", METRE), decimal("0.025", METRE)
    centre = Vector2(half * angles.cos(tilt) + thick * angles.sin(tilt),
                     half * angles.sin(tilt) + thick * angles.cos(tilt))  # fmt: skip
    floor = scene.add_static_body(
        "Floor",
        x=Vector2(decimal("1", METRE), decimal("-0.5", METRE)),
        shape=shapes.Box(decimal("6", METRE), decimal("1", METRE)),
    )
    scene.add_static_body(
        "Wall",
        x=Vector2(decimal("-0.5", METRE), decimal("2", METRE)),
        shape=shapes.Box(decimal("1", METRE), decimal("4", METRE)),
    )
    ladder = scene.add_rigid_body(
        "Ladder",
        x=centre,
        v=STILL,
        mass=decimal("10", KILOGRAM),
        shape=shapes.Box(decimal("3", METRE), decimal("0.05", METRE)),
        orientation=angles.degrees(decimal("180", DIMENSIONLESS)) - tilt,
    )
    scene.set_surface(floor.id, "mild steel")
    scene.set_surface(ladder.id, "mild steel")
    scene.set_friction(
        "mild steel",
        "mild steel",
        FRICTION["Mild steel on mild steel, dry, static"],
        FRICTION["Mild steel on mild steel, dry, sliding"],
    )
    scene.stop_at_time(decimal(stop, SECOND))


def ladder_stands(scene):
    _ladder(scene, "40", "0.3")


def ladder_slips(scene):
    _ladder(scene, "30", "0.1")


def pendulum_from_level(scene):
    """A 1 kg disc on a 1 m distance joint to a fixed point, released from level (A8.11)."""
    scene.set_axes(2)
    scene.set_step_size(decimal("0.001", SECOND))
    scene.set_planet("earth")
    bob = scene.add_rigid_body(
        "Bob",
        x=Vector2(decimal("1", METRE), 0.0 * METRE),
        v=STILL,
        mass=decimal("1", KILOGRAM),
        shape=shapes.Disc(decimal("0.05", METRE)),
    )
    scene.add_distance_joint(
        "Rod",
        bob.id,
        Vector2(decimal("1", METRE), 0.0 * METRE),
        anchor_second=Vector2(0.0 * METRE, 0.0 * METRE),
    )
    scene.set_position_correction("projection")
    scene.stop_at_time(decimal("0.62", SECOND))

# Coulomb's oak sleds (1785, arts. 9, 10 and 19): a sled of 2474 livres of weight on oak, its
# sliding after each rest age. The rest age is set at the start (A8.24, set_rest_age); the pull
# then rises from 99.9 % of the model's start at that rest age, ten times the start a second.
COULOMB_LOAD_LIVRES = 2474
LIVRE_KG = 0.4895  # the livre poids de marc: a conventional factor, untraced to a page (notes)
COULOMB_REST_AGES = (("1/2 s", "0.5", "586"), ("2 s", "2", "1106"),
                     ("1 min", "60", "1116"), ("2 h", "7200", "1116"))  # (label, s, livres)
PULL_RISE = 10.0  # the pull rises by this many times its start each second: above the rate
# at which the threshold itself rises at a half second (about 0.9 a second), or it never starts
PULL_BEGIN = 0.999  # the pull begins at this fraction of the model's start at the rest age
PULL_STEP = "0.0001"  # seconds between the pull's scheduled values: one step
KINETIC_MU = 0.108  # A8.3: the sliding coefficient the law starts at, Coulomb's art. 44 (the notes)
PULL_STOP = "0.02"  # seconds: every start falls within this window


def coulomb_law():
    """The saturating repose law of A8.24, Coulomb's oak fit (the notes, Coulomb's repose)."""
    from engine.tier8_constraints.friction import SaturatingRepose

    return SaturatingRepose(KINETIC_MU, 0.4647, 0.943)


def coulomb_mu(rest):
    """The model's static coefficient after `rest` seconds, as the law gives it (A8.24)."""
    law = coulomb_law()
    return (law.static_at(rest).lower + law.static_at(rest).upper) / 2


def coulomb_pull(rest, t, load_newtons):
    """The pull at time t (s) of a sled rested `rest` seconds: 99.9 % of the model's start, rising
    ten times the start each second; load_newtons is the sled's weight."""
    start = PULL_BEGIN * coulomb_mu(rest) * load_newtons
    return start * (1.0 + PULL_RISE * t)


def coulombs_repose(scene):
    """Four oak sleds, 2474 livres each, rested 1/2 s, 2 s, 1 min and 2 h (set as their rest
    ages, A8.24) and pulled from 99.9 % of the model's start; a watch shows each sled as it
    reaches 1 mm/s, and coulomb_starts reads each start from the constraints' log."""
    scene.set_axes(2)
    scene.set_step_size(decimal("0.0001", SECOND))
    scene.set_planet("earth")
    scene.set_collisions("contact")
    scene.set_restitution(decimal("0", DIMENSIONLESS))
    scene.set_solver("tier 8")
    scene.set_warm_starting(True)
    floor = scene.add_static_body(
        "Oak floor",
        x=Vector2(0.0 * METRE, decimal("-0.5", METRE)),
        shape=shapes.Box(decimal("40", METRE), decimal("1", METRE)),
    )
    mass = decimal(f"{COULOMB_LOAD_LIVRES * LIVRE_KG:.6f}", KILOGRAM)
    scene.set_surface(floor.id, "oak")
    scene.set_friction(
        "oak", "oak", decimal("0.4647", DIMENSIONLESS), decimal("0.108", DIMENSIONLESS),
        repose=coulomb_law(),
    )  # fmt: skip
    for k, (label, rest, _livres) in enumerate(COULOMB_REST_AGES):
        sled = scene.add_rigid_body(
            f"Sled {label}",
            x=Vector2(decimal(f"{-15 + 5 * k}", METRE), decimal("0.1", METRE)),
            v=STILL,
            mass=mass,
            shape=shapes.Box(decimal("1", METRE), decimal("0.2", METRE)),
        )
        scene.set_surface(sled.id, "oak")
        scene.set_rest_age(sled.id, floor.id, decimal(rest, SECOND))  # A8.24
        load = COULOMB_LOAD_LIVRES * LIVRE_KG * 9.82022  # N, the planet's pull at the ground
        scene.set_force(sled.id, "pull", Vector2(decimal(f"{coulomb_pull(float(rest), 0.0, load):.6f}", NEWTON), 0.0 * NEWTON))  # fmt: skip
        steps = round(float(PULL_STOP) / float(PULL_STEP))
        for n in range(1, steps + 1):
            t = n * float(PULL_STEP)
            scene.schedule_force(
                sled.id, decimal(f"{t:.6f}", SECOND), "pull",
                Vector2(decimal(f"{coulomb_pull(float(rest), t, load):.6f}", NEWTON), 0.0 * NEWTON),
            )  # fmt: skip
        scene.watch_velocity(sled.id, decimal("0.001", METRE_PER_SECOND), axis=0)
    scene.stop_at_time(decimal(PULL_STOP, SECOND))


def coulomb_starts(scene):
    """Each sled's start as the run gives it, read from the constraints' log (A8.1, A8.2, A8.24):
    the first step whose friction reached its ceiling, mu_s(t) N summed over the sled's points,
    and did not hold the pull. The start lies between the pull of the step before, which held, and
    the pull of that step, which did not; the run's start is the second. Beside it, Coulomb's
    start with its sigma (arts. 9 and 10, the dataset) and the model's start mu_s N at the rest
    age. A list of dicts, in the order of COULOMB_REST_AGES."""
    from simulation.datasets.coulomb_repose import COULOMB_REPOSE

    load = COULOMB_LOAD_LIVRES * LIVRE_KG * 9.82022  # N
    dt = float(PULL_STEP)
    labels = {
        "1/2 s": "III: 586 of 2474 livres, after 1/2 s",
        "2 s": "III: 1106 of 2474 livres, after 2 s",
        "1 min": "III: 1116 of 2474 livres, after 1 min and after 2 h",
        "2 h": "III: 1116 of 2474 livres, after 1 min and after 2 h",
    }
    sled_ids = {obj.name: obj.id for obj in scene.objects() if obj.name.startswith("Sled")}
    rows = []
    for label, rest, _livres in COULOMB_REST_AGES:
        sled = sled_ids[f"Sled {label}"]
        found = None
        for island in scene.constraint_state().log:
            if sled not in island.ids:
                continue
            friction = [r for r in island.rows if r["kind"] == "friction" and sled in r["ids"]]
            held = abs(sum(r["force"].value for r in friction))
            ceiling = sum(r["mu"].value * r["partner"].value for r in friction) / dt  # mu_s N
            if all(r["state"] == "sticks" for r in friction) and held >= ceiling * (1 - 1e-9):
                found = (island.time.value - dt, ceiling)  # A8.2: at the ceiling, pull not held
                break
        began, ceiling = found  # the step's pull is the one scheduled at its start
        measurement = COULOMB_REPOSE[labels[label]]
        rows.append({
            "label": label,
            "rest": float(rest),
            "rest_at_start": float(rest) + began,  # the counter, run on to the start's step
            "t_start": began,
            "held": coulomb_pull(float(rest), began - dt, load),  # the last pull held
            "ceiling": ceiling,  # the run's mu_s(t) N in the step it slipped
            "run": coulomb_pull(float(rest), began, load),  # the first pull not held
            "coulomb": measurement.value.value * load,
            "sigma": measurement.sigma.value * load,
            "model": coulomb_mu(float(rest)) * load,
        })
    for row in rows:
        row["run_sigma"] = (row["run"] - row["coulomb"]) / row["sigma"]
        row["model_sigma"] = (row["model"] - row["coulomb"]) / row["sigma"]
    return rows


TIER8_PRESETS = [
    Preset(
        "BLOCK_HOLDS_ON_A_SLOPE",
        "A steel block holds on a 30° steel slope",
        "The handbook's mild steel, μ_s = 0.74, holds a 1 kg block on a 30° slope: it needs "
        "4.91 N along the slope and the contact can give up to 6.29 N. Tier 8's answer to "
        "BLOCK_ON_A_FRICTIONLESS_SLOPE.",
        block_holds_on_a_slope,
        focus="Block",
        view="plane",
        tier=8,
    ),
    Preset(
        "BLOCK_SLIDES_DOWN_A_SLOPE",
        "A steel block slides down a 40° steel slope",
        "Past the angle of slip, atan 0.74 = 36.5°, static friction cannot hold the block, and "
        "kinetic friction, 0.57 of the push, leaves g (sin 40° − 0.57 cos 40°) = 2.02 m/s².",
        block_slides_down_a_slope,
        focus="Block",
        view="plane",
        tier=8,
    ),
    Preset(
        "AMONTONS_GREASED_THIRD",
        "Amontons's greased third on a 30° slope",
        "Amontons found in 1699 that greased iron, copper, lead and wood all rub with about a "
        "third of their load. A third cannot hold a block on a 30° slope, tan 30° = 0.577: it "
        "slides at g (sin 30° − cos 30° / 3) = 2.08 m/s².",
        amontons_greased_third,
        focus="Block",
        view="plane",
        tier=8,
    ),
    Preset(
        "SKATE_ON_AN_ICY_SLOPE",
        "A skate's blade on an icy slope",
        "Instrumented speed skates measured μ = 0.0046 on ice (de Koning and others, 1992): on "
        "a 30° slope the blade loses 0.039 m/s² of the frictionless 4.91 m/s².",
        skate_on_an_icy_slope,
        focus="Block",
        view="plane",
        tier=8,
    ),
    Preset(
        "A_WORLD_THAT_GRIPS_TWICE",
        "A world whose surfaces grip twice as hard as they press",
        "Chosen coefficients, μ_s = 2 and μ_k = 1.5, no surface on the Earth's: a block holds "
        "on a 60° slope, since tan 60° = 1.73 < 2. The angle of slip, atan 2 = 63.4°.",
        a_world_that_grips_twice,
        focus="Block",
        view="plane",
        tier=8,
    ),
    Preset(
        "STACK_RESTS",
        "Three stacked boxes rest, remembered",
        "Tier 7's three boxes, each step's solve started from the impulses of the step before "
        "(warm starting): the top box sinks 4.7 micrometres in the first step and rests for "
        "the second.",
        stack_rests,
        focus="Box 3",
        view="plane",
        tier=8,
    ),
    Preset(
        "STACK_WITHOUT_MEMORY",
        "Three stacked boxes, solved with no memory",
        "Tier 8's solver with warm starting off: each step's contacts are solved from zero, ten "
        "passes fall short of the weights, and the boxes sink, the limit Tier 7 lived in.",
        stack_without_memory,
        focus="Box 3",
        view="plane",
        tier=8,
    ),
    Preset(
        "FRICTION_THAT_PUSHES",
        "A universe whose sliding friction pushes",
        "A0.43 bends A8.3: μ_k = −0.2. A 1 kg block shoved at 1 m/s along a flat floor speeds up "
        "at 0.2 g = 1.96 m/s², to 2.96 m/s in a second, and the heat it leaves reads −3.89 J.",
        friction_that_pushes,
        focus="Block",
        view="plane",
        tier=8,
    ),
    Preset(
        "STATIC_BELOW_KINETIC",
        "A universe whose sliding grips harder than rest",
        "A0.43 bends A8.3: μ_s = 0.7, μ_k = 0.9 on a 40° slope. Rest cannot hold the block and "
        "sliding stops it at once: it stays, its friction 6.31 N, above its static ceiling 5.27 N.",
        static_below_kinetic,
        focus="Block",
        view="plane",
        tier=8,
    ),
    Preset(
        "CHAIN_OF_JOINTS",
        "A chain of five links on joints",
        "Five 0.2 kg discs hang one below another on 0.2 m joints from a pin. Each joint carries "
        "the weight below it: 9.82, 7.86, 5.89, 3.93 and 1.96 N.",
        chain_of_joints,
        focus="Link 5",
        view="plane",
        tier=8,
    ),
    Preset(
        "STACK_OF_TEN",
        "A stack of ten boxes",
        "Ten 1 kg boxes on a floor, remembered, 30 passes a step. The boxes rest, and the "
        "declared ranges grow from the first steps until they give out near 0.035 s.",
        stack_of_ten,
        focus="Box 10",
        view="plane",
        tier=8,
    ),
    Preset(
        "LADDER_STANDS",
        "A ladder stands at 40°",
        "A 3 m ladder on a mild steel floor against a frictionless wall needs a coefficient of "
        "0.588 at 40°; the handbook's 0.74 holds it. Its slip angle is 33.75°.",
        ladder_stands,
        focus="Ladder",
        view="plane",
        tier=8,
    ),
    Preset(
        "LADDER_SLIPS",
        "A ladder slips at 30°",
        "The same ladder at 30° needs 0.858, past the handbook's 0.74: its foot slides out and its "
        "top slides down the wall.",
        ladder_slips,
        focus="Ladder",
        view="plane",
        tier=8,
    ),
    Preset(
        "ROLLING_RACE",
        "A ball, a disc and a ring race down a 30° ramp",
        "Three steel rollers of one mass and one radius, let go together, roll at "
        "g sin θ / (1 + I/(m r²)): the ball (2/5) at 3.50 m/s², the disc (1/2) at 3.27 m/s², the "
        "ring (1) at 2.45 m/s². The mass and the radius cancel; the spread of the mass decides.",
        rolling_race,
        focus="Disc",
        view="plane",
        tier=8,
    ),
    Preset(
        "PENDULUM_FROM_LEVEL",
        "A pendulum on a joint, released from level",
        "A 1 kg disc on a 1 m rod to a fixed pin, let go level with the pin: it reaches the "
        "bottom at a quarter of the AGM's period, 0.5917 s; the small-angle formula's 0.5013 s "
        "lies outside the run's window.",
        pendulum_from_level,
        focus="Bob",
        view="plane",
        tier=8,
    ),
    Preset(
        "COULOMBS_REPOSE",
        "Coulomb's oak sleds, after their rests",
        "Four 2474-livre sleds on oak, rested 1/2 s, 2 s, 1 min and 2 h (A8.24), each pulled "
        "from 99.9 % of the model's start. Coulomb's starts, 586, 1106 and 1116 livres, with "
        "σ from their last printed digit.",
        coulombs_repose,
        focus="Sled 1/2 s",
        view="plane",
        tier=8,
    ),
]

__all__ = ["TIER8_PRESETS"]
