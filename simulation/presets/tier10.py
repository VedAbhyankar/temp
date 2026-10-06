"""Tier 10's presets: systems in generalized coordinates, each built from one function, L.

The spec's scenarios first: twin double pendulums that part (chaos), and one pendulum
stepped by three integrators, of which the symplectic one keeps H in a band. Then the
inventive ones: the race down a cycloid and a straight wire, a bead that climbs a
spinning hoop, a cloud of states that keeps its area, and orbits under laws of other
universes, r^-2.1 and r^-3 beside Newton's r^-2. Each build function calls the Scene's
public methods and nothing else, so its explainer can show the very same code.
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
from simulation.presets.preset import Preset

RATE = DIMENSIONLESS / SECOND


def _at_rest(*degrees):
    """A start at these angles, each at rest: (q, q_dot)."""
    return [Quantity(math.radians(d)) for d in degrees], [0.0 * RATE for _ in degrees]


def double_pendulum_twins(scene):
    scene.set_step_size(decimal("0.01", SECOND))
    scene.add_lagrangian_system("Pendulum", "double pendulum", _at_rest(120.0, 120.0))
    scene.set_system_integrator("Pendulum", "rk4")
    scene.add_twin("Twin", "Pendulum", "theta_1", 1e-9)
    scene.stop_at_time(decimal("18", SECOND))


def hamiltonian_kept(scene):
    scene.set_step_size(decimal("0.05", SECOND))
    for name, method in (("Euler", "forward-euler"), ("RK4", "rk4"), ("Verlet", "stormer-verlet")):
        scene.add_lagrangian_system(name, "pendulum", _at_rest(60.0))
        scene.set_system_integrator(name, method)
    scene.stop_at_time(decimal("100", SECOND))


def brachistochrone_race(scene):
    scene.set_step_size(decimal("0.001", SECOND))
    scene.add_lagrangian_system("Cycloid", "bead on a cycloid", _at_rest(-179.0))
    scene.set_system_integrator("Cycloid", "rk4")
    scene.add_lagrangian_system("Wire", "bead on a line", ([0.0 * METRE], [0.0 * METRE_PER_SECOND]))
    scene.add_lagrangian_system("Low on the cycloid", "bead on a cycloid", _at_rest(-60.0))
    scene.set_system_integrator("Low on the cycloid", "rk4")
    scene.stop_at_time(decimal("0.85", SECOND))


def bead_on_a_spinning_hoop(scene):
    scene.set_step_size(decimal("0.01", SECOND))
    for name, spin in (("Slow hoop", "4"), ("Fast hoop", "6")):
        scene.add_lagrangian_system(
            name, "bead on a hoop", _at_rest(10.0), {"spin": decimal(spin, RATE)}
        )
        scene.set_system_integrator(name, "implicit-midpoint", decimal("0.0025", SECOND))
    scene.stop_at_time(decimal("5", SECOND))


def liouville_blob(scene):
    scene.set_step_size(decimal("0.0319", SECOND))
    for name, method in (("Verlet", "stormer-verlet"), ("Euler", "forward-euler")):
        scene.add_lagrangian_system(name, "pendulum", _at_rest(60.0))
        scene.set_system_integrator(name, method)
        scene.add_phase_cloud(f"{name}'s cloud", name, 0.2, 0.6, 64)
    scene.stop_at_time(decimal("3.19", SECOND))


def inverse_cube_universe(scene):
    scene.set_step_size(decimal("0.01", SECOND))
    start = (
        [decimal("1", METRE), 0.0 * DIMENSIONLESS],
        [0.0 * METRE_PER_SECOND, decimal("1.02", RATE)],
    )
    for name, exponent in (("Newton's law, n = 2", 2.0), ("n = 2.1", 2.1)):
        scene.add_lagrangian_system(name, "central power", start, {"exponent": exponent})
        scene.set_system_integrator(name, "rk4")
    nudged = (
        [decimal("1", METRE), 0.0 * DIMENSIONLESS],
        [0.0 * METRE_PER_SECOND, decimal("1.01", RATE)],
    )
    scene.add_lagrangian_system("n = 3, nudged 1% fast", "central power", nudged, {"exponent": 3.0})
    scene.set_system_integrator("n = 3, nudged 1% fast", "rk4")
    scene.stop_at_time(decimal("15", SECOND))


TIER10_PRESETS = [
    Preset(
        "DOUBLE_PENDULUM_TWINS",
        "Twin double pendulums part",
        "Two double pendulums let go at 120 degrees, one a billionth of a radian further: "
        "they move as one for seconds, then part completely.",
        double_pendulum_twins,
        focus="Pendulum",
        view="plane",
        tier=10,
    ),
    Preset(
        "HAMILTONIAN_KEPT",
        "Three integrators, one pendulum",
        "A 1 m pendulum at 60 degrees stepped every 0.05 s by forward Euler, RK4 and "
        "Stormer-Verlet: only the symplectic step keeps H in a band that does not grow.",
        hamiltonian_kept,
        focus="Verlet",
        view="plane",
        tier=10,
    ),
    Preset(
        "BRACHISTOCHRONE_RACE",
        "The quickest way down",
        "Beads race 1 m down and pi/2 m along, on a cycloid and on a straight wire: the "
        "longer cycloid wins, and a bead let go lower on it arrives at the same moment.",
        brachistochrone_race,
        focus="Cycloid",
        view="plane",
        tier=10,
    ),
    Preset(
        "BEAD_ON_A_SPINNING_HOOP",
        "A bead climbs a spinning hoop",
        "A bead on a 0.5 m hoop turned at 4 rad/s swings about the bottom; turned at "
        "6 rad/s, past 4.43175 rad/s, it climbs to swing about 56.937 degrees.",
        bead_on_a_spinning_hoop,
        focus="Fast hoop",
        view="solid",
        tier=10,
    ),
    Preset(
        "LIOUVILLE_BLOB",
        "A cloud of states keeps its area",
        "A loop of pendulum states about a release at 60 degrees, stepped at omega h = 0.1: "
        "under Stormer-Verlet it shears and keeps its area; under forward Euler it grows.",
        liouville_blob,
        focus="Verlet",
        view="plane",
        tier=10,
    ),
    Preset(
        "INVERSE_CUBE_UNIVERSE",
        "Orbits in other universes",
        "A body about a centre pulling as r^-2, r^-2.1 and r^-3: Newton's ellipse closes, "
        "the r^-2.1 orbit's axis turns 19.473 degrees a turn, and the r^-3 orbit spirals out.",
        inverse_cube_universe,
        focus="n = 2.1",
        view="plane",
        tier=10,
    ),
]
