"""The simulation layer's assumptions of Tier 6, as a registry of its own (consolidation item 111).

Moved from simulation/epistemic/assumptions.py with its entries unchanged; simulation/epistemic/registry.py discovers this module.
"""

from physics.assumptions.tier0 import Assumption

_SCENE = "simulation.scene.Scene"
_TURN = "tests/test_simulation_rotation.py::"

ASSUMPTIONS = (
    Assumption(
        "A6.9",
        "A rigid body is a body with a mass and a shape, in a plane",
        "A scene of two axes may hold rigid bodies: bodies with a mass, a shape, an angle and a "
        "spin. A new mass keeps the shape, and the moment of inertia follows it; a reset brings "
        "back the start angle, spin and torques.",
        [f"{_SCENE}.add_rigid_body", f"{_SCENE}.set_mass", f"{_SCENE}.reset"],
        [f"{_TURN}test_a_wheel_turned_by_a_motor_is_checked_every_step_and_reset_to_its_start"],
    ),
    Assumption(
        "A6.10",
        "Torques by name",
        "A rigid body's named torques act from when they are set until changed or ended, each "
        "step, beside its forces; their sum over the moment of inertia turns it.",
        [f"{_SCENE}.set_torque", f"{_SCENE}.torques", f"{_SCENE}._step_once"],
        [f"{_TURN}test_a_wheel_turned_by_a_motor_is_checked_every_step_and_reset_to_its_start"],
    ),
    Assumption(
        "A6.11",
        "The turning is checked every step",
        "A rigid body's angle and spin have a calculator of their own, in closed form under the "
        "torques in force, begun again at every change of torque and every edit by hand; after "
        "every step the simulated angle and spin must agree with it, or the step fails. Under "
        "the World a rigid body turns by the scene's integrator.",
        [
            f"{_SCENE}._spin",
            f"{_SCENE}._set_spin",
            f"{_SCENE}._validate",
            f"{_SCENE}._step_once",
            "simulation.scene.Spin",
        ],  # fmt: skip
        [
            f"{_TURN}test_a_wheel_turned_by_a_motor_is_checked_every_step_and_reset_to_its_start",
            f"{_TURN}test_under_velocity_verlet_the_turning_is_exact_under_a_constant_torque",
        ],
    ),
    Assumption(
        "A6.12",
        "The turning is read",
        "A rigid body's angle, spin, angular acceleration, moment of inertia, torques, angular "
        "momentum and rotational energy are read beside the calculator's angle and spin.",
        [f"{_SCENE}.turning_of", "simulation.observables.readings.turning"],
        [f"{_TURN}test_a_snapshot_reads_a_rigid_bodys_turning"],
    ),
    Assumption(
        "A6.13",
        "A frame that turns with a rigid body",
        "Tier 6 re-opened: a frame riding a rigid body may turn with it, its axes at the body's "
        "angle θ, turning at ω with α the body's named torques over its moment of inertia. A "
        "body reads x' = Rᵀ (x - X), and its acceleration there by the product rule. The first "
        "two laws hold there once four forces are counted: the frame force -m Rᵀ A, the "
        "centrifugal m ω² x', the Coriolis -2 m ω k × v' and the Euler -m α k × x'. After every "
        "step, counted, the two computations must agree within their ranges, or the step "
        "fails. Only in a plane (A6.5).",
        [
            f"{_SCENE}.set_frame",
            "simulation.mechanics.frames.observe",
            "simulation.mechanics.frames.check",
            "simulation.mechanics.frames._spin",
            "physics.rotation.frames.seen",
            "physics.rotation.frames.motion",
            "physics.rotation.frames.forces",
        ],
        [
            f"{_TURN}test_read_from_a_merry_go_round_a_free_ball_curves_until_its_four_forces"
            "_are_counted",
            f"{_TURN}test_a_turning_force_left_out_of_the_count_fails_the_step",
        ],
    ),
    Assumption(
        "A6.21",
        "A body turning in three axes is a system on the scene's clock",
        "Tier 6 re-opened: a scene may hold bodies turning in three axes about centres that "
        "stay put, each stepped in sub-steps of its own to the scene's time and reset with the "
        "scene. Point masses on circular orbits about its centre turn it by their gradient "
        "(A6.19). A free body is checked after every step: its angular momentum in space and its "
        "energy must agree with their start, or the step fails. Each is watched for a flip, a "
        "tumble, a swing or the turning of its pole.",
        [f"{_SCENE}.add_body_in_space", "simulation.mixins.bodies_in_space.BodyInSpace",
         "simulation.mixins.bodies_in_space.BodyInSpace.advance_to",
         "simulation.mixins.bodies_in_space.BodyInSpace.check",
         "simulation.mixins.bodies_in_space.BodyInSpace.reset",
         "simulation.mixins.bodies_in_space.Orbiter"],  # fmt: skip
        ["tests/test_tier6_space.py::test_the_racket_preset_flips_at_the_calculators_half_period"
         "_and_keeps_its_angular_momentum"],  # fmt: skip
    ),
)

TIER = 6
LAYER = "simulation"
