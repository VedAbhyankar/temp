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
from engine.tier2_dynamics.units import KILOGRAM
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
]

__all__ = ["TIER8_PRESETS"]
