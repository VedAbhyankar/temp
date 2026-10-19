"""Tier 6's presets: rigid bodies that turn. A wheel keeps its spin; a motor's
torque spins a wheel up and a brake's slows a flywheel to rest; one torque on
three shapes of one mass turns them at three rates; a spinning baton thrown in
Earth's field turns steadily while its centre runs a parabola. Each turning is
checked every step against its own calculator, theta0 + omega0 t + 1/2 alpha t^2.
Each build function calls the Scene's public methods and nothing else, written
out in full so its explainer can show the very same code.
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
from engine.tier6_rotation.units import NEWTON_METRE, RADIAN_PER_SECOND
from simulation.datasets import find
from simulation.presets.preset import Preset

EARTH_SPIN = decimal("7.292115e-5", RADIAN_PER_SECOND)  # IERS Conventions (2010), Table 1.2
BLUMENAU = decimal("-26.9208", DIMENSIONLESS)  # degrees; Scatena and Cammarosano (2026)
OBSERVATOIRE = (  # degrees north: 48 deg 50 min 11 sec, the Paris Observatory (datasets/foucault_1851.py)
    decimal("48", DIMENSIONLESS)
    + decimal("50", DIMENSIONLESS) / decimal("60", DIMENSIONLESS)
    + decimal("11", DIMENSIONLESS) / decimal("3600", DIMENSIONLESS)
)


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
    scene.set_planet("earth")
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


def foucault_pendulum_at_blumenau(scene):
    scene.set_axes(2)
    scene.set_step_size(decimal("0.001", SECOND))
    vertical_spin = EARTH_SPIN * angles.sin(angles.degrees(BLUMENAU))  # Ω sin λ, south: < 0
    floor = scene.add_rigid_body(
        "Floor",
        x=Vector2(0.0 * METRE, 0.0 * METRE),
        v=Vector2(0.0 * METRE_PER_SECOND, 0.0 * METRE_PER_SECOND),
        mass=decimal("1000", KILOGRAM),
        shape=shapes.Disc(decimal("1", METRE)),
        omega=vertical_spin,
    )
    bob = scene.add_body(
        "Bob",
        x=Vector2(decimal("0.1", METRE), 0.0 * METRE),
        v=Vector2(0.0 * METRE_PER_SECOND, 0.0 * METRE_PER_SECOND),
        mass=decimal("7", KILOGRAM),
    )
    pull = decimal("28.64", NEWTON / METRE)  # m g / L: 7 kg x 9.8202 m/s^2 / 2.4 m
    scene.add_spring("String's pull", bob.id, pull, anchor=Vector2(0.0 * METRE, 0.0 * METRE),
                     rest_length=0.0 * METRE)  # fmt: skip
    scene.set_frame(floor.id, turning=True)
    scene.stop_at_time(decimal("0.5", SECOND))


def foucault_pendulum_at_the_observatoire(scene):
    scene.set_axes(2)
    scene.set_step_size(decimal("0.001", SECOND))
    vertical_spin = EARTH_SPIN * angles.sin(angles.degrees(OBSERVATOIRE))  # Ω sin λ, north: > 0
    floor = scene.add_rigid_body(
        "Floor",
        x=Vector2(0.0 * METRE, 0.0 * METRE),
        v=Vector2(0.0 * METRE_PER_SECOND, 0.0 * METRE_PER_SECOND),
        mass=decimal("1000", KILOGRAM),
        shape=shapes.Disc(decimal("1", METRE)),
        omega=vertical_spin,
    )
    bob = scene.add_body(
        "Bob",
        x=Vector2(decimal("0.1", METRE), 0.0 * METRE),
        v=Vector2(0.0 * METRE_PER_SECOND, 0.0 * METRE_PER_SECOND),
        mass=decimal("5", KILOGRAM),  # the cellar sphere's; no mass printed for the 11 m bob
    )
    pull = decimal("4.464", NEWTON / METRE)  # m g / L: 5 kg x 9.8202 m/s^2 / 11 m
    scene.add_spring("Wire's pull", bob.id, pull, anchor=Vector2(0.0 * METRE, 0.0 * METRE),
                     rest_length=0.0 * METRE)  # fmt: skip
    scene.set_frame(floor.id, turning=True)
    scene.stop_at_time(decimal("0.5", SECOND))


def foucault_pendulum_on_a_turntable(scene):
    scene.set_axes(2)
    scene.set_step_size(decimal("0.005", SECOND))
    scene.set_integrator("velocity verlet")
    floor = scene.add_rigid_body(
        "Turntable",
        x=Vector2(0.0 * METRE, 0.0 * METRE),
        v=Vector2(0.0 * METRE_PER_SECOND, 0.0 * METRE_PER_SECOND),
        mass=decimal("1000", KILOGRAM),
        shape=shapes.Disc(decimal("1", METRE)),
        omega=decimal(
            "0.3", RADIAN_PER_SECOND
        ),  # thousands of times the Earth's spin share, Omega sin(lat)
    )
    bob = scene.add_body(
        "Bob",
        x=Vector2(decimal("0.1", METRE), 0.0 * METRE),
        v=Vector2(0.0 * METRE_PER_SECOND, 0.0 * METRE_PER_SECOND),
        mass=decimal("7", KILOGRAM),
    )
    pull = decimal("28.64", NEWTON / METRE)  # m g / L: 7 kg x 9.8202 m/s^2 / 2.4 m
    scene.add_spring("String's pull", bob.id, pull, anchor=Vector2(0.0 * METRE, 0.0 * METRE),
                     rest_length=0.0 * METRE)  # fmt: skip
    scene.set_frame(floor.id, turning=True)
    scene.stop_at_time(decimal("10", SECOND))


def plane_turning(scene):
    """The rate the bob's bearing turns in the floor's frame, x' × v' / |x'|², in rad/s."""
    _, bob = scene.frame_view()
    x, v = bob["x"], bob["v"]
    return x.cross(v) * (1 / x.dot(x))


def foucault_evidence(scene):
    """The bob's bearing turning in the floor's frame beside Blumenau's four runs."""
    dataset = find("PENDULUMS")
    rate = plane_turning(scene)
    return [
        ("Newton's laws read on the turning Earth", rate, dataset[f"Blumenau, run {run}"])
        for run in (1, 2, 3, 4)
    ]


def foucault_observatoire_evidence(scene):
    """The bob's bearing turning in the floor's frame beside Foucault's 1851 bound."""
    limit = find("FOUCAULT_1851")[
        "Foucault's cave: the plane's turning, below a full turn in 24 hours"
    ]
    return [("Foucault's sine law on the turning Earth", plane_turning(scene), limit)]


def rod_from_lumps(scene):
    scene.set_axes(2)
    scene.set_step_size(decimal("0.001", SECOND))
    for count, height in ((2, "4"), (4, "3.3"), (8, "2.6"), (16, "1.9"), (32, "1.2"), (64, "0.5")):
        rod = scene.add_rigid_body(
            f"Rod of {count} lumps",
            x=Vector2(0.0 * METRE, decimal(height, METRE)),
            v=Vector2(0.0 * METRE_PER_SECOND, 0.0 * METRE_PER_SECOND),
            mass=decimal("1", KILOGRAM),
            shape=shapes.LumpedRod(decimal("1", METRE), count),
        )
        scene.set_torque(rod.id, "twist", decimal("1", NEWTON_METRE))
    scene.stop_at_time(decimal("0.5", SECOND))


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
        stacked=True,
        shows=("velocity", "acceleration", "forces"),
        tier=6,
    ),
    Preset(
        "FOUCAULT_PENDULUM_AT_BLUMENAU",
        "Foucault's pendulum on the turning Earth",
        "A 2.4 m pendulum at 26.9 deg S, swinging in a plane fixed among the stars, read from "
        "the floor turning beneath it at the Earth's spin times sin 26.9 deg: its plane turns "
        "anticlockwise at 6.81 deg an hour, beside the 6.8 to 7.1 measured there in 2026.",
        foucault_pendulum_at_blumenau,
        focus="Bob",
        view="plane",
        tier=6,
        evidence=foucault_evidence,
    ),
    Preset(
        "FOUCAULT_PENDULUM_ON_A_TURNTABLE",
        "Foucault's pendulum on a turntable, in three axes",
        "A 2.4 m pendulum over a turntable spinning at 0.3 rad/s: its plane stays fixed on the "
        "ground and turns at -0.3 rad/s on the turntable, a straight swing there and a twisting "
        "plane here, drawn with time up so the twist can be turned in the hand.",
        foucault_pendulum_on_a_turntable,
        focus="Bob",
        view="plane",
        stacked=True,
        shows=("velocity", "acceleration", "forces"),
        tier=6,
    ),
    Preset(
        "FOUCAULT_PENDULUM_AT_THE_OBSERVATOIRE",
        "Foucault's 11 m pendulum at the Paris Observatory",
        "An 11 m pendulum at 48 deg 50 min 11 sec N, swinging in a plane fixed among the stars, "
        "read from the floor turning beneath it at the Earth's spin times sin 48.84 deg: its "
        "plane turns clockwise at 11.32 deg an hour, below the full turn in 24 hours that "
        "Foucault's 1851 cave showed.",
        foucault_pendulum_at_the_observatoire,
        focus="Bob",
        view="plane",
        tier=6,
        evidence=foucault_observatoire_evidence,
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
        "A baton thrown up at (2, 9.8) m/s on the Earth, spinning twice a second: its centre "
        "runs a parabola back to its height at 1.996 s, and it turns steadily through nearly "
        "four turns.",
        spinning_baton,
        focus="Baton",
        view="plane",
        strobe=decimal("0.1", SECOND),
        tier=6,
    ),
    Preset(
        "ROD_FROM_LUMPS",
        "A rod from lumps",
        "A 1 m rod of 1 kg as 2, 4, 8, 16, 32 and 64 equal lumps, each struck by one torque. "
        "The sum of m x^2 over the lumps falls short of the thin rod's mL^2/12 by mL^2/(12 N^2): "
        "the run's gap is read beside that, and its criterion is the lump spacing against the rod.",
        rod_from_lumps,
        focus="Rod of 64 lumps",
        view="plane",
        tier=6,
    ),
]
