"""Tier 6's presets: rigid bodies that turn. A wheel keeps its spin; a motor's
torque spins a wheel up and a brake's slows a flywheel to rest; one torque on
three shapes of one mass turns them at three rates; a spinning baton thrown in
Earth's field turns steadily while its centre runs a parabola. Each turning is
checked every step against its own calculator, theta0 + omega0 t + 1/2 alpha t^2.
Each preset is built from its program, worlds/tier6/KEY.scene (language_spec.md 11.4); the Foucault pendulums
state Tier 9 (their string's spring, A9.1) and so list under Tier 9. What stays Python here is the evidence
functions of the two pendulums that carry a dataset's runs (evidence_kept.KEPT_TIER6).
"""

from mathematics.core.quantity import DIMENSIONLESS, decimal
from mathematics.core.units_rotation import RADIAN_PER_SECOND
from simulation.datasets import find
from simulation.presets.programs import from_programs

EARTH_SPIN = decimal("7.292115e-5", RADIAN_PER_SECOND)  # IERS Conventions (2010), Table 1.2
BLUMENAU = decimal("-26.9208", DIMENSIONLESS)  # degrees; Scatena and Cammarosano (2026)
OBSERVATOIRE = (  # degrees north: 48 deg 50 min 11 sec, the Paris Observatory (datasets/foucault_1851.py)
    decimal("48", DIMENSIONLESS)
    + decimal("50", DIMENSIONLESS) / decimal("60", DIMENSIONLESS)
    + decimal("11", DIMENSIONLESS) / decimal("3600", DIMENSIONLESS)
)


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


TIER6_PRESETS = from_programs(
    6,
    (
        "BALL_ACROSS_A_MERRY_GO_ROUND",
        "FOUCAULT_PENDULUM_AT_BLUMENAU",
        "FOUCAULT_PENDULUM_ON_A_TURNTABLE",
        "FOUCAULT_PENDULUM_AT_THE_OBSERVATOIRE",
        "SPINNING_WHEEL",
        "MOTOR_SPINS_A_WHEEL",
        "BRAKED_FLYWHEEL",
        "ONE_TORQUE_THREE_SHAPES",
        "SPINNING_BATON",
        "ROD_FROM_LUMPS",
    ),
)
