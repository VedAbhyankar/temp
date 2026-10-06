"""Tier 6's presets: rigid bodies that turn. A wheel keeps its spin; a motor's
torque spins a wheel up and a brake's slows a flywheel to rest; one torque on
three shapes of one mass turns them at three rates; a spinning baton thrown in
Earth's field turns steadily while its centre runs a parabola. Each turning is
checked every step against its own calculator, theta0 + omega0 t + 1/2 alpha t^2.
Each build function calls the Scene's public methods and nothing else, written
out in full so its explainer can show the very same code.
"""

from engine.tier0_kinematics_scalar.quantity import (
    METRE,
    METRE_PER_SECOND,
    METRE_PER_SECOND_SQUARED,
    SECOND,
    decimal,
)
from engine.tier1_vectors.vector import Vector2
from engine.tier2_dynamics.units import KILOGRAM
from engine.tier6_rotation import shapes
from engine.tier6_rotation.units import NEWTON_METRE, RADIAN_PER_SECOND
from simulation.presets.preset import Preset


def spinning_wheel(scene):
    scene.set_axes(2)
    scene.set_step_size(decimal("0.01", SECOND))
    scene.add_rigid_body(
        "Wheel",
        x=Vector2(0.0 * METRE, 0.0 * METRE),
        v=Vector2(0.0 * METRE_PER_SECOND, 0.0 * METRE_PER_SECOND),
        mass=decimal("2", KILOGRAM),
        shape=shapes.Disc(decimal("0.5", METRE)),
        omega=decimal("3", RADIAN_PER_SECOND),
    )
    scene.stop_at_time(decimal("5", SECOND))


def motor_spins_a_wheel(scene):
    scene.set_axes(2)
    scene.set_step_size(decimal("0.001", SECOND))
    wheel = scene.add_rigid_body(
        "Wheel",
        x=Vector2(0.0 * METRE, 0.0 * METRE),
        v=Vector2(0.0 * METRE_PER_SECOND, 0.0 * METRE_PER_SECOND),
        mass=decimal("4", KILOGRAM),
        shape=shapes.Disc(decimal("0.5", METRE)),
    )
    scene.set_torque(wheel.id, "motor", decimal("5", NEWTON_METRE))
    scene.stop_at_time(decimal("2", SECOND))


def braked_flywheel(scene):
    scene.set_axes(2)
    scene.set_step_size(decimal("0.001", SECOND))
    flywheel = scene.add_rigid_body(
        "Flywheel",
        x=Vector2(0.0 * METRE, 0.0 * METRE),
        v=Vector2(0.0 * METRE_PER_SECOND, 0.0 * METRE_PER_SECOND),
        mass=decimal("20", KILOGRAM),
        shape=shapes.Disc(decimal("0.3", METRE)),
        omega=decimal("50", RADIAN_PER_SECOND),
    )
    scene.set_torque(flywheel.id, "brake", decimal("-9", NEWTON_METRE))
    scene.stop_at_time(decimal("4.5", SECOND))


def one_torque_three_shapes(scene):
    scene.set_axes(2)
    scene.set_step_size(decimal("0.001", SECOND))
    for name, x, shape in (
        ("Disc", "-2", shapes.Disc(decimal("0.5", METRE))),
        ("Square", "0", shapes.Box(decimal("1", METRE), decimal("1", METRE))),
        ("Rod", "2", shapes.Box(decimal("1", METRE), 0.0 * METRE)),
    ):
        body = scene.add_rigid_body(
            name,
            x=Vector2(decimal(x, METRE), 0.0 * METRE),
            v=Vector2(0.0 * METRE_PER_SECOND, 0.0 * METRE_PER_SECOND),
            mass=decimal("6", KILOGRAM),
            shape=shape,
        )
        scene.set_torque(body.id, "twist", decimal("1", NEWTON_METRE))
    scene.stop_at_time(decimal("2", SECOND))


def spinning_baton(scene):
    scene.set_axes(2)
    scene.set_step_size(decimal("0.001", SECOND))
    scene.set_integrator("velocity verlet")
    scene.set_gravity(
        Vector2(0.0 * METRE_PER_SECOND_SQUARED, decimal("-9.8", METRE_PER_SECOND_SQUARED))
    )
    baton = scene.add_rigid_body(
        "Baton",
        x=Vector2(0.0 * METRE, decimal("1.5", METRE)),
        v=Vector2(decimal("2", METRE_PER_SECOND), decimal("9.8", METRE_PER_SECOND)),
        mass=decimal("0.5", KILOGRAM),
        shape=shapes.Box(decimal("0.8", METRE), 0.0 * METRE),
        omega=decimal("12.566", RADIAN_PER_SECOND),
    )
    scene.stop_when(scene.watch_position(baton.id, decimal("1.5", METRE), axis=1))


def ball_across_a_merry_go_round(scene):
    scene.set_axes(2)
    scene.set_step_size(decimal("0.01", SECOND))
    ride = scene.add_rigid_body(
        "Merry-go-round",
        x=Vector2(0.0 * METRE, 0.0 * METRE),
        v=Vector2(0.0 * METRE_PER_SECOND, 0.0 * METRE_PER_SECOND),
        mass=decimal("200", KILOGRAM),
        shape=shapes.Disc(decimal("2", METRE)),
        omega=decimal("1", RADIAN_PER_SECOND),
    )
    scene.add_body(
        "Ball",
        x=Vector2(decimal("-2", METRE), 0.0 * METRE),
        v=Vector2(decimal("2", METRE_PER_SECOND), 0.0 * METRE_PER_SECOND),
        mass=decimal("0.5", KILOGRAM),
    )
    scene.set_frame(ride.id, turning=True)
    scene.stop_at_time(decimal("2", SECOND))


TIER6_PRESETS = [
    Preset(
        "BALL_ACROSS_A_MERRY_GO_ROUND",
        "A ball across a merry-go-round",
        "A ball slides straight across a merry-go-round turning at 1 rad/s; read from the "
        "ride, it curves, pushed by no force, until the centrifugal and Coriolis forces are "
        "counted.",
        ball_across_a_merry_go_round,
        focus="Ball",
        view="plane",
        strobe=decimal("0.5", SECOND),
        tier=6,
    ),
    Preset(
        "SPINNING_WHEEL",
        "A wheel keeps its spin",
        "A 2 kg disc of radius 0.5 m spinning at 3 rad/s with no torque keeps its spin and its "
        "angular momentum, 0.75 kg m^2/s, and turns through 15 rad in 5 s.",
        spinning_wheel,
        focus="Wheel",
        view="plane",
        tier=6,
    ),
    Preset(
        "MOTOR_SPINS_A_WHEEL",
        "A motor spins a wheel",
        "5 N m on a wheel of 0.5 kg m^2 gives 10 rad/s^2: after 2 s it turns at 20 rad/s, "
        "through 20 rad, the torque times the time over I.",
        motor_spins_a_wheel,
        focus="Wheel",
        view="plane",
        tier=6,
    ),
    Preset(
        "BRAKED_FLYWHEEL",
        "A braked flywheel",
        "A 20 kg flywheel of radius 0.3 m at 50 rad/s, braked by 9 N m, slows at 10 rad/s^2 "
        "and stops after 5 s; at 4.5 s it turns at 5 rad/s.",
        braked_flywheel,
        focus="Flywheel",
        view="plane",
        tier=6,
    ),
    Preset(
        "ONE_TORQUE_THREE_SHAPES",
        "One torque, three shapes",
        "1 N m on a disc, a square and a rod of 6 kg each turns them at 1.33, 1 and 2 rad/s^2: "
        "the farther the mass from the centre, the larger I and the slower the turning.",
        one_torque_three_shapes,
        focus="Square",
        view="plane",
        tier=6,
    ),
    Preset(
        "SPINNING_BATON",
        "A spinning baton thrown up",
        "A baton thrown up at (2, 9.8) m/s spinning twice a second: its centre runs a parabola "
        "and comes back to its height after 2 s, and it turns steadily through four turns.",
        spinning_baton,
        focus="Baton",
        view="plane",
        strobe=decimal("0.1", SECOND),
        tier=6,
    ),
]
