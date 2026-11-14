"""Tier 4's presets: scenes for every kind of collision and impulse Tier 4 can
model. Bodies with a mass are given a radius, which says only whether two of
them touch; the scene collides them elastically or makes them stick, or lets
them pass through each other; a named force acting for a time gives a body an
impulse. Momentum is read from each run, and nothing in a step uses it: the
scene logs each contact with its momentum and kinetic energy before and after. Each build
function calls the Scene's public methods and nothing else, written out in
full so its explainer can show the very same code.
"""

from engine.tier0_kinematics_scalar.quantity import (
    METRE,
    METRE_PER_SECOND,
    SECOND,
    decimal,
)
from engine.tier1_vectors.vector import Vector2, Vector3
from engine.tier2_dynamics.units import KILOGRAM, NEWTON
from simulation.datasets.collisions import COLLISIONS
from simulation.datasets.robins import ROBINS_DEDUCED_SPEED
from simulation.presets.evidence import restitution, third_law_evidence
from simulation.presets.preset import Preset


def stop_shot(scene):
    scene.set_axes(2)
    scene.set_step_size(decimal("0.0001", SECOND))
    scene.set_collisions("elastic")
    cue = scene.add_body(
        "Cue ball",
        x=Vector2(0.0 * METRE, 0.0 * METRE),
        v=Vector2(decimal("2", METRE_PER_SECOND), 0.0 * METRE_PER_SECOND),
        mass=decimal("0.17", KILOGRAM),
        radius=decimal("0.0285", METRE),
    )
    target = scene.add_body(
        "Object ball",
        x=Vector2(decimal("0.5", METRE), 0.0 * METRE),
        v=Vector2(0.0 * METRE_PER_SECOND, 0.0 * METRE_PER_SECOND),
        mass=decimal("0.17", KILOGRAM),
        radius=decimal("0.0285", METRE),
    )
    scene.watch_meeting(cue.id, target.id, axis=0)
    scene.watch_position(target.id, decimal("1", METRE), axis=0)
    scene.stop_at_time(decimal("0.5", SECOND))


def passing_through(scene):
    scene.set_axes(2)
    scene.set_step_size(decimal("0.0001", SECOND))
    scene.set_collisions(None)
    cue = scene.add_body(
        "Cue ball",
        x=Vector2(0.0 * METRE, 0.0 * METRE),
        v=Vector2(decimal("2", METRE_PER_SECOND), 0.0 * METRE_PER_SECOND),
        mass=decimal("0.17", KILOGRAM),
        radius=decimal("0.0285", METRE),
    )
    target = scene.add_body(
        "Object ball",
        x=Vector2(decimal("0.5", METRE), 0.0 * METRE),
        v=Vector2(0.0 * METRE_PER_SECOND, 0.0 * METRE_PER_SECOND),
        mass=decimal("0.17", KILOGRAM),
        radius=decimal("0.0285", METRE),
    )
    scene.watch_meeting(cue.id, target.id, axis=0)
    scene.watch_position(target.id, decimal("1", METRE), axis=0)
    scene.stop_at_time(decimal("0.5", SECOND))


def gliders_exchange(scene):
    scene.set_axes(2)
    scene.set_step_size(decimal("0.0001", SECOND))
    scene.set_collisions("elastic")
    left = scene.add_body(
        "Left glider",
        x=Vector2(0.0 * METRE, 0.0 * METRE),
        v=Vector2(decimal("3", METRE_PER_SECOND), 0.0 * METRE_PER_SECOND),
        mass=decimal("1", KILOGRAM),
        radius=decimal("0.05", METRE),
    )
    scene.add_body(
        "Right glider",
        x=Vector2(decimal("0.5", METRE), 0.0 * METRE),
        v=Vector2(decimal("-1", METRE_PER_SECOND), 0.0 * METRE_PER_SECOND),
        mass=decimal("1", KILOGRAM),
        radius=decimal("0.05", METRE),
    )
    scene.watch_position(left.id, 0.0 * METRE, axis=0)
    scene.stop_at_time(decimal("0.5", SECOND))


def bowling(scene):
    scene.set_axes(2)
    scene.set_step_size(decimal("0.0001", SECOND))
    scene.set_collisions("elastic")
    scene.add_body(
        "Bowling ball",
        x=Vector2(0.0 * METRE, 0.0 * METRE),
        v=Vector2(decimal("5", METRE_PER_SECOND), 0.0 * METRE_PER_SECOND),
        mass=decimal("6", KILOGRAM),
        radius=decimal("0.11", METRE),
    )
    pin = scene.add_body(
        "Pin",
        x=Vector2(decimal("1", METRE), 0.0 * METRE),
        v=Vector2(0.0 * METRE_PER_SECOND, 0.0 * METRE_PER_SECOND),
        mass=decimal("1.5", KILOGRAM),
        radius=decimal("0.06", METRE),
    )
    scene.watch_position(pin.id, decimal("2", METRE), axis=0)
    scene.stop_at_time(decimal("0.5", SECOND))


def tennis_and_basketball(scene):
    scene.set_axes(2)
    scene.set_step_size(decimal("0.0001", SECOND))
    scene.set_collisions("elastic")
    tennis = scene.add_body(
        "Tennis ball",
        x=Vector2(0.0 * METRE, 0.0 * METRE),
        v=Vector2(decimal("10", METRE_PER_SECOND), 0.0 * METRE_PER_SECOND),
        mass=decimal("0.06", KILOGRAM),
        radius=decimal("0.033", METRE),
    )
    scene.add_body(
        "Basketball",
        x=Vector2(decimal("1", METRE), 0.0 * METRE),
        v=Vector2(0.0 * METRE_PER_SECOND, 0.0 * METRE_PER_SECOND),
        mass=decimal("0.54", KILOGRAM),
        radius=decimal("0.116", METRE),
    )
    scene.watch_position(tennis.id, 0.0 * METRE, axis=0)
    scene.stop_at_time(decimal("0.3", SECOND))


def gliders_stick(scene):
    scene.set_axes(2)
    scene.set_step_size(decimal("0.0001", SECOND))
    scene.set_collisions("stick")
    scene.add_body(
        "Heavy glider",
        x=Vector2(0.0 * METRE, 0.0 * METRE),
        v=Vector2(decimal("3", METRE_PER_SECOND), 0.0 * METRE_PER_SECOND),
        mass=decimal("2", KILOGRAM),
        radius=decimal("0.05", METRE),
    )
    light = scene.add_body(
        "Light glider",
        x=Vector2(decimal("0.7", METRE), 0.0 * METRE),
        v=Vector2(0.0 * METRE_PER_SECOND, 0.0 * METRE_PER_SECOND),
        mass=decimal("1", KILOGRAM),
        radius=decimal("0.05", METRE),
    )
    scene.watch_position(light.id, decimal("1", METRE), axis=0)
    scene.stop_at_time(decimal("0.6", SECOND))


def rear_end(scene):
    scene.set_axes(2)
    scene.set_step_size(decimal("0.001", SECOND))
    scene.set_collisions("stick")
    behind = scene.add_body(
        "Car behind",
        x=Vector2(0.0 * METRE, 0.0 * METRE),
        v=Vector2(decimal("20", METRE_PER_SECOND), 0.0 * METRE_PER_SECOND),
        mass=decimal("1500", KILOGRAM),
        radius=decimal("2.25", METRE),
    )
    scene.add_body(
        "Car ahead",
        x=Vector2(decimal("34.5", METRE), 0.0 * METRE),
        v=Vector2(decimal("10", METRE_PER_SECOND), 0.0 * METRE_PER_SECOND),
        mass=decimal("1000", KILOGRAM),
        radius=decimal("2.25", METRE),
    )
    scene.watch_position(behind.id, decimal("76", METRE), axis=0)
    scene.stop_at_time(decimal("5", SECOND))


def tackle(scene):
    scene.set_axes(2)
    scene.set_step_size(decimal("0.0001", SECOND))
    scene.set_collisions("stick")
    scene.add_body(
        "Runner",
        x=Vector2(0.0 * METRE, 0.0 * METRE),
        v=Vector2(decimal("3", METRE_PER_SECOND), 0.0 * METRE_PER_SECOND),
        mass=decimal("100", KILOGRAM),
        radius=decimal("0.3", METRE),
    )
    scene.add_body(
        "Tackler",
        x=Vector2(decimal("2.7", METRE), 0.0 * METRE),
        v=Vector2(decimal("-4", METRE_PER_SECOND), 0.0 * METRE_PER_SECOND),
        mass=decimal("75", KILOGRAM),
        radius=decimal("0.3", METRE),
    )
    scene.stop_at_time(decimal("0.6", SECOND))


def crossroads(scene):
    scene.set_axes(2)
    scene.set_step_size(decimal("0.001", SECOND))
    scene.set_collisions("stick")
    scene.add_body(
        "Eastbound car",
        x=Vector2(decimal("-40", METRE), 0.0 * METRE),
        v=Vector2(decimal("20", METRE_PER_SECOND), 0.0 * METRE_PER_SECOND),
        mass=decimal("1000", KILOGRAM),
        radius=decimal("2.25", METRE),
    )
    scene.add_body(
        "Northbound van",
        x=Vector2(0.0 * METRE, decimal("-20", METRE)),
        v=Vector2(0.0 * METRE_PER_SECOND, decimal("10", METRE_PER_SECOND)),
        mass=decimal("1500", KILOGRAM),
        radius=decimal("2.25", METRE),
    )
    scene.stop_at_time(decimal("3", SECOND))


def cut_shot(scene):
    scene.set_axes(2)
    scene.set_step_size(decimal("0.00001", SECOND))
    scene.set_collisions("elastic")
    scene.add_body(
        "Cue ball",
        x=Vector2(0.0 * METRE, 0.0 * METRE),
        v=Vector2(decimal("2", METRE_PER_SECOND), 0.0 * METRE_PER_SECOND),
        mass=decimal("0.17", KILOGRAM),
        radius=decimal("0.0285", METRE),
    )
    scene.add_body(
        "Object ball",
        x=Vector2(decimal("0.1456", METRE), decimal("0.0342", METRE)),
        v=Vector2(0.0 * METRE_PER_SECOND, 0.0 * METRE_PER_SECOND),
        mass=decimal("0.17", KILOGRAM),
        radius=decimal("0.0285", METRE),
    )
    scene.stop_at_time(decimal("0.15", SECOND))


def glancing_pucks(scene):
    scene.set_axes(2)
    scene.set_step_size(decimal("0.00001", SECOND))
    scene.set_collisions("elastic")
    scene.add_body(
        "Heavy puck",
        x=Vector2(0.0 * METRE, 0.0 * METRE),
        v=Vector2(decimal("5", METRE_PER_SECOND), 0.0 * METRE_PER_SECOND),
        mass=decimal("0.3", KILOGRAM),
        radius=decimal("0.05", METRE),
    )
    scene.add_body(
        "Light puck",
        x=Vector2(decimal("0.33", METRE), decimal("0.06", METRE)),
        v=Vector2(0.0 * METRE_PER_SECOND, 0.0 * METRE_PER_SECOND),
        mass=decimal("0.1", KILOGRAM),
        radius=decimal("0.05", METRE),
    )
    scene.stop_at_time(decimal("0.15", SECOND))


def collision_in_space(scene):
    scene.set_axes(3)
    scene.set_step_size(decimal("0.00001", SECOND))
    scene.set_collisions("elastic")
    scene.add_body(
        "Thrown ball",
        x=Vector3(0.0 * METRE, 0.0 * METRE, 0.0 * METRE),
        v=Vector3(decimal("4.5", METRE_PER_SECOND), 0.0 * METRE_PER_SECOND, 0.0 * METRE_PER_SECOND),
        mass=decimal("0.5", KILOGRAM),
        radius=decimal("0.06", METRE),
    )
    scene.add_body(
        "Floating ball",
        x=Vector3(decimal("0.215", METRE), decimal("0.04", METRE), decimal("0.08", METRE)),
        v=Vector3(0.0 * METRE_PER_SECOND, 0.0 * METRE_PER_SECOND, 0.0 * METRE_PER_SECOND),
        mass=decimal("0.5", KILOGRAM),
        radius=decimal("0.06", METRE),
    )
    scene.stop_at_time(decimal("0.15", SECOND))


def row_of_balls(scene):
    scene.set_axes(2)
    scene.set_step_size(decimal("0.0001", SECOND))
    scene.set_collisions("elastic")
    for name, along, speed in (
        ("Ball 1", "0", "1"),
        ("Ball 2", "0.1", "0"),
        ("Ball 3", "0.2", "0"),
        ("Ball 4", "0.3", "0"),
        ("Ball 5", "0.4", "0"),
    ):
        ball = scene.add_body(
            name,
            x=Vector2(decimal(along, METRE), 0.0 * METRE),
            v=Vector2(decimal(speed, METRE_PER_SECOND), 0.0 * METRE_PER_SECOND),
            mass=decimal("0.1", KILOGRAM),
            radius=decimal("0.0125", METRE),
        )
    scene.watch_position(ball.id, decimal("0.5", METRE), axis=0)
    scene.stop_at_time(decimal("0.5", SECOND))


def air_table(scene):
    scene.set_axes(2)
    scene.set_step_size(decimal("0.0001", SECOND))
    scene.set_collisions("elastic")
    for name, mass, x, y, vx, vy in (
        ("Puck A", "0.2", "0.5", "0.1", "1", "0.5"),
        ("Puck B", "0.1", "1", "-0.2", "-1", "0.5"),
        ("Puck C", "0.1", "0.6", "-0.2", "1", "1"),
        ("Puck D", "0.3", "1.1", "0.2", "0", "0"),
    ):
        scene.add_body(
            name,
            x=Vector2(decimal(x, METRE), decimal(y, METRE)),
            v=Vector2(decimal(vx, METRE_PER_SECOND), decimal(vy, METRE_PER_SECOND)),
            mass=decimal(mass, KILOGRAM),
            radius=decimal("0.05", METRE),
        )
    scene.stop_at_time(decimal("2", SECOND))


def sled_push(scene):
    scene.set_axes(2)
    scene.set_step_size(decimal("0.001", SECOND))
    sled = scene.add_body(
        "Sled",
        x=Vector2(0.0 * METRE, 0.0 * METRE),
        v=Vector2(0.0 * METRE_PER_SECOND, 0.0 * METRE_PER_SECOND),
        mass=decimal("20", KILOGRAM),
    )
    scene.set_force(sled.id, "push", Vector2(decimal("200", NEWTON), 0.0 * NEWTON))
    scene.schedule_force(sled.id, decimal("2", SECOND), "push", None)
    scene.watch_velocity(sled.id, decimal("10", METRE_PER_SECOND), axis=0)
    scene.stop_at_time(decimal("3", SECOND))


def puck_struck_sideways(scene):
    scene.set_axes(2)
    scene.set_step_size(decimal("0.0001", SECOND))
    puck = scene.add_body(
        "Puck",
        x=Vector2(0.0 * METRE, 0.0 * METRE),
        v=Vector2(decimal("10", METRE_PER_SECOND), 0.0 * METRE_PER_SECOND),
        mass=decimal("0.17", KILOGRAM),
    )
    scene.schedule_force(
        puck.id, decimal("0.1", SECOND), "stick", Vector2(0.0 * NEWTON, decimal("340", NEWTON))
    )
    scene.schedule_force(puck.id, decimal("0.105", SECOND), "stick", None)
    scene.watch_velocity(puck.id, decimal("5", METRE_PER_SECOND), axis=1)
    scene.stop_at_time(decimal("0.3", SECOND))


def gliders_pushed_apart(scene):
    scene.set_axes(2)
    scene.set_step_size(decimal("0.0001", SECOND))
    scene.set_collisions("elastic")
    light = scene.add_body(
        "Light glider",
        x=Vector2(0.0 * METRE, 0.0 * METRE),
        v=Vector2(0.0 * METRE_PER_SECOND, 0.0 * METRE_PER_SECOND),
        mass=decimal("1", KILOGRAM),
        radius=decimal("0.05", METRE),
    )
    heavy = scene.add_body(
        "Heavy glider",
        x=Vector2(decimal("0.1", METRE), 0.0 * METRE),
        v=Vector2(0.0 * METRE_PER_SECOND, 0.0 * METRE_PER_SECOND),
        mass=decimal("2", KILOGRAM),
        radius=decimal("0.05", METRE),
    )
    scene.set_force_pair(heavy.id, light.id, "push", Vector2(decimal("60", NEWTON), 0.0 * NEWTON))
    scene.schedule_force_pair(heavy.id, light.id, decimal("0.1", SECOND), "push", None)
    scene.watch_velocity(light.id, decimal("-3", METRE_PER_SECOND), axis=0)
    scene.watch_velocity(heavy.id, decimal("1.5", METRE_PER_SECOND), axis=0)
    scene.stop_at_time(decimal("0.5", SECOND))


def thrown_at_each_other(scene):
    scene.set_axes(2)
    scene.set_step_size(decimal("0.0001", SECOND))
    scene.set_planet("earth")
    scene.set_collisions("elastic")
    basketball = scene.add_body(
        "Basketball",
        x=Vector2(decimal("-5", METRE), decimal("2", METRE)),
        v=Vector2(decimal("5", METRE_PER_SECOND), decimal("5", METRE_PER_SECOND)),
        mass=decimal("0.6", KILOGRAM),
        radius=decimal("0.12", METRE),
    )
    softball = scene.add_body(
        "Softball",
        x=Vector2(decimal("5", METRE), decimal("2", METRE)),
        v=Vector2(decimal("-5", METRE_PER_SECOND), decimal("5", METRE_PER_SECOND)),
        mass=decimal("0.2", KILOGRAM),
        radius=decimal("0.048", METRE),
    )
    scene.watch_position(softball.id, 0.0 * METRE, axis=1)
    scene.stop_when(scene.watch_position(basketball.id, 0.0 * METRE, axis=1))


def huygens_and_wren(scene):
    scene.set_axes(2)
    scene.set_step_size(decimal("0.0001", SECOND))
    scene.set_collisions("elastic")
    for row, y, first, second in (
        ("Equal", "0.6", ("1", "-0.5", "2"), ("1", "0", "0")),
        ("Boat", "0.2", ("1", "-0.5", "3"), ("1", "0", "1")),
        ("Inverse", "-0.2", ("1", "-0.5", "3"), ("3", "0.5", "-1")),
        ("Heavy at rest", "-0.6", ("1", "-0.5", "4"), ("3", "0.5", "0")),
    ):
        for side, (mass, x, v) in (("A", first), ("B", second)):
            scene.add_body(
                f"{row} {side}",
                x=Vector2(decimal(x, METRE), decimal(y, METRE)),
                v=Vector2(decimal(v, METRE_PER_SECOND), 0.0 * METRE_PER_SECOND),
                mass=decimal(mass, KILOGRAM),
                radius=decimal("0.05", METRE),
            )
    scene.stop_at_time(decimal("0.5", SECOND))


def _huygens_evidence(scene):
    """Each pair's changes of motion beside Newton's pendulums, the law of Huygens and Wren
    keeping them equal and opposite (A0.40)."""
    rows = []
    for row in ("Equal", "Boat", "Inverse", "Heavy at rest"):
        kept = third_law_evidence(f"{row} A", f"{row} B", f"Huygens and Wren, {row.lower()}")
        rows += kept(scene)
    return rows


def robins_pendulum(scene):
    scene.set_axes(2)
    scene.set_step_size(decimal("0.00001", SECOND))
    scene.set_collisions("stick")
    scene.add_body(
        "Ball",
        x=Vector2(decimal("-0.206", METRE), 0.0 * METRE),
        v=Vector2(ROBINS_DEDUCED_SPEED.value, 0.0 * METRE_PER_SECOND),
        mass=decimal("0.03", KILOGRAM),
        radius=decimal("0.006", METRE),
    )
    scene.add_body(
        "Pendulum block",
        x=Vector2(0.0 * METRE, 0.0 * METRE),
        v=Vector2(0.0 * METRE_PER_SECOND, 0.0 * METRE_PER_SECOND),
        mass=decimal("20", KILOGRAM),
        radius=decimal("0.15", METRE),
    )
    scene.stop_at_time(decimal("0.001", SECOND))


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


TIER4_PRESETS = [
    Preset(
        "STOP_SHOT",
        "The stop shot",
        "A 0.17 kg billiard ball at 2 m/s strikes an identical ball at rest head on: it stops dead, and the other leaves at 2 m/s, momentum and kinetic energy both kept.",
        stop_shot,
        focus="Cue ball",
        view="plane",
        strobe=decimal("0.05", SECOND),
        tier=4,
        evidence=_collision_evidence("Cue ball", "Object ball"),
    ),
    Preset(
        "PASSING_THROUGH",
        "Balls that pass through",
        "The stop shot with collisions off: the cue ball passes through the object ball at 0.25 s and runs on at 2 m/s, as every body did before Tier 4.",
        passing_through,
        focus="Cue ball",
        view="plane",
        strobe=decimal("0.05", SECOND),
        tier=4,
    ),
    Preset(
        "GLIDERS_EXCHANGE",
        "Equal gliders exchange velocities",
        "Two 1 kg gliders meeting head on at 3 m/s and −1 m/s leave at −1 m/s and 3 m/s: equal masses in an elastic collision exchange velocities.",
        gliders_exchange,
        focus="Left glider",
        view="plane",
        strobe=decimal("0.05", SECOND),
        tier=4,
        evidence=_collision_evidence("Left glider", "Right glider"),
    ),
    Preset(
        "BOWLING",
        "A bowling ball and a pin",
        "A 6 kg ball at 5 m/s strikes a 1.5 kg pin at rest: the ball goes on at 3 m/s and the pin flies off at 8 m/s, faster than the ball ever went.",
        bowling,
        focus="Pin",
        view="plane",
        strobe=decimal("0.05", SECOND),
        tier=4,
    ),
    Preset(
        "TENNIS_AND_BASKETBALL",
        "A tennis ball bounces off a basketball",
        "A 0.06 kg tennis ball at 10 m/s strikes a 0.54 kg basketball at rest: it bounces back at 8 m/s, and the basketball moves off at 2 m/s.",
        tennis_and_basketball,
        focus="Tennis ball",
        view="plane",
        strobe=decimal("0.025", SECOND),
        tier=4,
    ),
    Preset(
        "GLIDERS_STICK",
        "Gliders that stick",
        "The spec's scenario: 2 kg at 3 m/s sticks to 1 kg at rest, and the pair moves on at 2 m/s; momentum is kept, and kinetic energy falls from 9 J to 6 J.",
        gliders_stick,
        focus="Light glider",
        view="plane",
        strobe=decimal("0.05", SECOND),
        tier=4,
        evidence=_collision_evidence("Heavy glider", "Light glider"),
    ),
    Preset(
        "REAR_END",
        "A rear-end collision",
        "A 1500 kg car at 20 m/s runs into a 1000 kg car ahead at 10 m/s, and they lock together at 16 m/s; 30 kJ of kinetic energy is lost.",
        rear_end,
        focus="Car behind",
        view="plane",
        strobe=decimal("0.5", SECOND),
        tier=4,
    ),
    Preset(
        "TACKLE",
        "A head-on tackle",
        "A 100 kg runner at 3 m/s and a 75 kg tackler at −4 m/s have no momentum between them: they collide, hold on, and stop dead, all 1050 J of kinetic energy gone.",
        tackle,
        focus="Runner",
        view="plane",
        strobe=decimal("0.05", SECOND),
        tier=4,
    ),
    Preset(
        "CROSSROADS",
        "A crash at a crossroads",
        "A 1000 kg car going east at 20 m/s and a 1500 kg van going north at 10 m/s lock together and slide off at 10 m/s, 37 degrees north of east.",
        crossroads,
        focus="Eastbound car",
        view="plane",
        strobe=decimal("0.25", SECOND),
        tier=4,
    ),
    Preset(
        "CUT_SHOT",
        "A cut shot",
        "The spec's scenario in a plane: a cue ball strikes an identical ball off centre, and the two leave at right angles, the object ball along the line of centres.",
        cut_shot,
        focus="Object ball",
        view="plane",
        strobe=decimal("0.025", SECOND),
        tier=4,
    ),
    Preset(
        "GLANCING_PUCKS",
        "Glancing pucks of unequal mass",
        "A 0.3 kg puck at 5 m/s strikes a 0.1 kg puck off centre: the light puck leaves along the line of centres at 6 m/s and the heavy one swerves; the angle between them is less than a right angle.",
        glancing_pucks,
        focus="Light puck",
        view="plane",
        strobe=decimal("0.025", SECOND),
        tier=4,
    ),
    Preset(
        "COLLISION_IN_SPACE",
        "A collision in space",
        "A thrown ball strikes a floating ball of equal mass off centre in three dimensions: the floating ball leaves along the line of centres at 3 m/s, and the two leave at right angles.",
        collision_in_space,
        focus="Floating ball",
        view="solid",
        strobe=decimal("0.025", SECOND),
        tier=4,
    ),
    Preset(
        "ROW_OF_BALLS",
        "Momentum handed down a row",
        "A ball at 1 m/s strikes the first of four at rest in a row: each collision hands the whole momentum on, and the last ball leaves at 1 m/s.",
        row_of_balls,
        focus="Ball 5",
        view="plane",
        strobe=decimal("0.05", SECOND),
        tier=4,
    ),
    Preset(
        "AIR_TABLE",
        "Four pucks on an air table",
        "Four pucks of unequal masses collide four times; through every collision the table's total momentum stays (0.2, 0.25) kg m/s and its kinetic energy 0.2875 J.",
        air_table,
        focus="Puck C",
        view="plane",
        strobe=decimal("0.25", SECOND),
        tier=4,
    ),
    Preset(
        "SLED_PUSH",
        "An impulse moves a sled",
        "200 N for 2 s on a 20 kg sled is an impulse of 400 N s, and the sled goes on at 20 m/s: the impulse is the change of momentum.",
        sled_push,
        focus="Sled",
        view="plane",
        strobe=decimal("0.5", SECOND),
        tier=4,
    ),
    Preset(
        "PUCK_STRUCK_SIDEWAYS",
        "A puck struck sideways",
        "A 0.17 kg puck at 10 m/s is struck sideways by 340 N for 5 ms, an impulse of 1.7 N s: it leaves at 10 m/s sideways too, at 45 degrees.",
        puck_struck_sideways,
        focus="Puck",
        view="plane",
        strobe=decimal("0.05", SECOND),
        tier=4,
    ),
    Preset(
        "GLIDERS_PUSHED_APART",
        "Gliders pushed apart from rest",
        "1 kg and 2 kg gliders at rest are pushed apart by 60 N for 0.1 s: they leave at −6 m/s and 3 m/s, and the total momentum stays zero.",
        gliders_pushed_apart,
        focus="Light glider",
        view="plane",
        strobe=decimal("0.05", SECOND),
        tier=4,
    ),
    Preset(
        "THROWN_AT_EACH_OTHER",
        "Balls thrown at each other",
        "A basketball and a softball thrown at each other on the Earth collide in the air: the basketball drops straight down and the softball flies back at 10 m/s. The collision keeps momentum; the Earth's pull changes it between collisions.",
        thrown_at_each_other,
        focus="Softball",
        view="plane",
        strobe=decimal("0.1", SECOND),
        tier=4,
    ),
    Preset(
        "HUYGENS_AND_WREN",
        "Huygens and Wren's hard bodies",
        "The rules Huygens and Wren sent the Royal Society in 1668, run: equal bodies "
        "exchange speeds, on the shore and on a moving boat; bodies with speeds inverse to "
        "their sizes rebound with their own speeds; and every pair keeps its momentum, its "
        "relative speed reversed and its sum of m v².",
        huygens_and_wren,
        focus="Inverse A",
        view="plane",
        strobe=decimal("0.05", SECOND),
        tier=4,
        evidence=_huygens_evidence,
    ),
    Preset(
        "ROBINS_PENDULUM",
        "Robins's ballistic pendulum",
        "A 30 g ball at 500.177 m/s, Robins's 1641 feet a second, buries itself in a 20 kg block: "
        "the pair moves off at 0.749141 m/s, 99.85% of the ball's energy lost, and the block's swing on a 2 m "
        "suspension, a chord of 0.338 m, gives back the ball's speed through momentum alone.",
        robins_pendulum,
        focus="Pendulum block",
        view="plane",
        tier=4,
        evidence=third_law_evidence("Ball", "Pendulum block", "Momentum kept in the collision"),
    ),
]
