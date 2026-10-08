"""Tier 10's historical presets of orbits and stability (B7 of docs/plans/historical_presets.md).

Henon and Heiles's sections at their three energies; Newton's reading of the Moon's apse,
the exponent 2 4/243 and the Sun's share; Stephenson and Kapitza's pendulum that stands on
a shaken pivot; Hyperion's tumble in Wisdom, Peale and Mignard's planar model. Each build
function calls the Scene's public methods and nothing else.
"""

import math

from engine.tier0_kinematics_scalar.quantity import (
    DIMENSIONLESS,
    METRE,
    METRE_PER_SECOND,
    SECOND,
    Quantity,
    decimal,
)
from engine.tier2_dynamics.units import KILOGRAM, NEWTON
from simulation import readings
from simulation.data import Source, stated
from simulation.presets.preset import Preset

RATE = DIMENSIONLESS / SECOND
PRINCIPIA = Source(
    "I. Newton, Philosophiae Naturalis Principia Mathematica (1687), Book I, Prop. 45, "
    "Cor. 2, in A. Motte's translation as printed in New York, 1846",
    "Book I, Section IX",
)


def _henon_heiles_start(energy, y):
    """At x = 0 and height y, moving along x alone, with H = `energy` J."""
    across = math.sqrt(2.0 * energy - y * y + 2.0 * y**3 / 3.0)
    return ([decimal("0", METRE), decimal(repr(y), METRE)],
            [decimal(f"{across:.15g}", METRE_PER_SECOND), 0.0 * METRE_PER_SECOND])  # fmt: skip


def henon_heiles_sections(scene):
    scene.set_step_size(decimal("0.05", SECOND))
    for name, energy, y in (("E = 1/12", 1 / 12, 0.1), ("E = 1/8", 1 / 8, -0.2),
                            ("E = 1/6", 1 / 6, -0.2)):  # fmt: skip
        scene.add_lagrangian_system(name, "henon heiles", _henon_heiles_start(energy, y))
        scene.set_system_integrator(name, "rk4", decimal("0.025", SECOND))
        scene.add_twin(f"Twin at {name}", name, "y", 1e-9)
        scene.add_section(f"Section at {name}", name, 0, 0.0, upward=True)
    scene.stop_at_time(decimal("500", SECOND))


NEWTON_UNITS = {"pull": decimal("1", NEWTON), "scale": decimal("1", METRE),
                "mass": decimal("1", KILOGRAM)}  # fmt: skip
SUN_SHARE = decimal("100", DIMENSIONLESS) / decimal("35745", DIMENSIONLESS)  # 1/357.45


def _near_circle(pull_share):
    """At r = 1 m, moving out at 0.01 m/s and round at the circular rate sqrt(`pull_share`)
    rad/s, where the net pull at 1 m is `pull_share` N on 1 kg: an orbit 1% from a circle."""
    return ([decimal("1", METRE), 0.0 * DIMENSIONLESS],
            [decimal("0.01", METRE_PER_SECOND), decimal(f"{math.sqrt(pull_share):.15g}", RATE)])


def newtons_apsidal_advance(scene):
    scene.set_step_size(decimal("0.02", SECOND))
    for name, exponent in (("Inverse square", 2.0), ("Newton's 2 4/243", 2.0 + 4.0 / 243.0)):
        scene.add_lagrangian_system(name, "central power", _near_circle(1.0),
                                    {**NEWTON_UNITS, "exponent": exponent})  # fmt: skip
        scene.set_system_integrator(name, "rk4")
    scene.add_typed_system(
        "Inverse square less the Sun's share",
        [("r", METRE), ("phi", DIMENSIONLESS)],
        {**NEWTON_UNITS, "share": SUN_SHARE},
        "0.5*mass*(r_dot^2 + r^2*phi_dot^2)",
        "-pull*scale^2/r - share*pull*r^2/(2*scale)",
        _near_circle(1.0 - 100.0 / 35745.0),
    )
    scene.set_system_integrator("Inverse square less the Sun's share", "rk4")
    scene.stop_at_time(decimal("120", SECOND))


def apse_advance(scene, name):
    """The mean turn of the apse, in degrees a revolution: the angle phi at each least r
    (a parabola through three logged steps), their mean step less 360 degrees."""
    run = readings.trajectory(scene, name)
    r = [q[0] for q in run["q"]]
    phi = [q[1] for q in run["q"]]
    angles = []
    for k in range(1, len(r) - 1):
        if r[k] < r[k - 1] and r[k] <= r[k + 1]:
            bend = r[k - 1] - 2.0 * r[k] + r[k + 1]
            shift = 0.5 * (r[k - 1] - r[k + 1]) / bend
            angles.append(phi[k] + shift * 0.5 * (phi[k + 1] - phi[k - 1]))
    turns = [b - a for a, b in zip(angles, angles[1:])]
    return math.degrees(sum(turns) / len(turns)) - 360.0


def newtons_apse_evidence(scene):
    """The run's apse turns beside the figures Newton states."""
    three = stated("The Moon's apse, as Newton states it: three degrees a revolution", "3",
                   DIMENSIONLESS, PRINCIPIA)  # fmt: skip
    half = stated("The Sun's share as Newton computes it: 1 deg 31 min 28 sec a revolution",
                  "1.52444444", DIMENSIONLESS, PRINCIPIA)  # fmt: skip
    return [
        ("A pull as r^-(2 4/243), the run's turn in degrees",
         Quantity(apse_advance(scene, "Newton's 2 4/243")), three),
        ("The inverse square less 1/357.45 of it at the mean distance, the run's turn",
         Quantity(apse_advance(scene, "Inverse square less the Sun's share")), half),
    ]  # fmt: skip


def stephenson_kapitza_pendulum(scene):
    scene.set_step_size(decimal("0.001", SECOND))
    tilted = ([Quantity(math.pi - 0.1)], [0.0 * RATE])
    for name, spin in (("Shaken at 150 rad/s", "150"), ("Shaken at 80 rad/s", "80"),
                       ("Pivot held still", "0")):  # fmt: skip
        scene.add_lagrangian_system(name, "shaken pendulum", tilted,
                                    {"spin": decimal(spin, RATE)})  # fmt: skip
        scene.set_system_integrator(name, "rk4", decimal("0.0002", SECOND))
    scene.stop_at_time(decimal("2", SECOND))


HYPERION_A = decimal("1.4815e9", METRE)  # JPL's mean elements
SATURN_GM = 3.79405848418e16  # m^3/s^2, JPL's DE440 page


def _hyperion_start(eccentricity, tilt):
    """At periapse, r = a (1 - e), at the vis-viva speed; the long axis `tilt` radians from
    Saturn's direction, turning at the mean motion."""
    a = HYPERION_A.value
    r = a * (1.0 - eccentricity)
    orbit_rate = math.sqrt(SATURN_GM * (1.0 + eccentricity) / r) / r
    mean_motion = math.sqrt(SATURN_GM / a**3)
    return ([decimal(f"{r:.12g}", METRE), 0.0 * DIMENSIONLESS, Quantity(tilt)],
            [0.0 * METRE_PER_SECOND, decimal(f"{orbit_rate:.12g}", RATE),
             decimal(f"{mean_motion:.12g}", RATE)])  # fmt: skip


def hyperion_tumbles(scene):
    scene.set_step_size(decimal("9197", SECOND))  # 1/200 of the 21.29-day orbit
    for name, eccentricity, tilt in (("Hyperion, e = 0.1", 0.1, 1.2),
                                     ("On a circle, e = 0", 0.0, 0.2)):  # fmt: skip
        scene.add_lagrangian_system(name, "spin orbit", _hyperion_start(eccentricity, tilt))
        scene.set_system_integrator(name, "rk4")
        scene.add_twin(f"Twin of {name.split(',')[0]}", name, "theta", 1e-9)
        scene.add_section(f"Periapse, {name}", name, 1, 0.0, upward=True, period=2.0 * math.pi)
    scene.stop_at_time(decimal("7.3576e7", SECOND))  # 8000 steps, 40 orbits


TIER10_ORBIT_PRESETS = [
    Preset(
        "HENON_HEILES_SECTIONS",
        "Henon and Heiles's sections",
        "A star in Henon and Heiles's potential at their energies 1/12, 1/8 and 1/6, cut where "
        "x = 0: closed curves at 1/12, a scattered sea at 1/6, and a twin that parts there.",
        henon_heiles_sections,
        focus="E = 1/6",
        view="systems",
        tier=10,
    ),
    Preset(
        "NEWTONS_APSIDAL_ADVANCE",
        "Newton reads the Moon's apse",
        "Three near-circular orbits: the inverse square closes; Newton's r^-(2 4/243) turns "
        "its apse 3 degrees a revolution; the inverse square less the Sun's 1/357.45 turns it "
        "1 deg 31 min 28 sec, half the Moon's, as Newton found.",
        newtons_apsidal_advance,
        focus="Newton's 2 4/243",
        view="systems",
        tier=10,
        evidence=newtons_apse_evidence,
    ),
    Preset(
        "STEPHENSON_KAPITZA_PENDULUM",
        "A pendulum stands on a shaken pivot",
        "Three 0.2 m pendulums let go 0.1 rad from the top, their pivots shaken 2 cm at 150 "
        "and 80 rad/s and held still: above Kapitza's 99.097 rad/s it stands; below it falls.",
        stephenson_kapitza_pendulum,
        focus="Shaken at 150 rad/s",
        view="systems",
        tier=10,
    ),
    Preset(
        "HYPERION_TUMBLES",
        "Hyperion tumbles",
        "Saturn's moon Hyperion in Wisdom, Peale and Mignard's planar model, omega_0 = 0.89 "
        "on an orbit of e = 0.1: its spin at each periapse scatters and its twin parts within "
        "orbits; on a circle the same body rocks about facing Saturn.",
        hyperion_tumbles,
        focus="Hyperion, e = 0.1",
        view="systems",
        tier=10,
    ),
]
