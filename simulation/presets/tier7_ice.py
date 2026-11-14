"""Tier 7's ice spheres: a restitution that falls with the impact speed (A7.23), from Bridges,
Hatzes and Lin's experiments (1984, 1988).

Two presets. An ice sphere of 2.75 cm radius falls onto a fixed ice floor from a height of a
few micrometres, so that its first impact is at 0.5 cm/s, and each later impact is read against
the law. Beside it, a sphere of the same mass and size falls from the same height with e = 0.4
for every impact, as a pair's own restitution: the bounce heights of the one form a geometric
sequence, those of the other do not. The sphere's mass is chosen (0.1 kg), since e does not
depend on it (A7.23). Derivations: docs/tier_notes/tier7.md, "A restitution that depends on the
speed"; the data: simulation/datasets/ice_restitution.py.
"""

from engine.tier0_kinematics_scalar.quantity import (
    DIMENSIONLESS,
    METRE,
    METRE_PER_SECOND,
    SECOND,
    decimal,
)
from engine.tier1_vectors.vector import Vector2
from engine.tier2_dynamics.units import KILOGRAM
from engine.tier6_rotation import shapes
from simulation.datasets.ice_restitution import ice_law
from simulation.presets.preset import Preset

RADIUS = "0.0275"  # m: 2.75 cm, Paper I's spheres (Hatzes, Bridges and Lin 1988, §1, p. 1092)
MASS = "0.1"  # kg: chosen (an ice sphere of 2.75 cm holds 0.080 kg at 917 kg/m³); e does not depend on it (A7.23)
DROP = "1.27"  # micrometres: the height from which the first impact is 0.5 cm/s (v = sqrt(2 g h))
CONSTANT_E = "0.4"  # the constant restitution the second sphere has at every impact, chosen
STEP = "0.000001"  # s: a flight at 0.04 cm/s lasts 2v/g = 82 µs; a contact is found up to g dt late
STOP = "0.00124"  # s: after the fourth impact, at 0.052 cm/s, the last the law is stated for
STOP_BESIDE = "0.00115"  # s: after the constant sphere's fourth impact, before its flights of 27, 11, 4, 2 µs


def _floor(scene):
    """A fixed floor of ice whose top lies at height zero (the planet's pull is Earth's)."""
    return scene.add_static_body(
        "Ice floor",
        x=Vector2(0.0 * METRE, decimal("-0.5", METRE)),
        shape=shapes.Box(decimal("4", METRE), decimal("1", METRE)),
    )


def _sphere(scene, name, x):
    """An ice sphere of 2.75 cm radius, at rest, its lowest point the drop above the floor."""
    height = decimal(RADIUS, METRE) + decimal(DROP, METRE) * decimal("0.000001", DIMENSIONLESS)
    return scene.add_rigid_body(
        name,
        x=Vector2(decimal(x, METRE), height),
        v=Vector2(0.0 * METRE_PER_SECOND, 0.0 * METRE_PER_SECOND),
        mass=decimal(MASS, KILOGRAM),
        shape=shapes.Disc(decimal(RADIUS, METRE)),
    )


def _ground(scene):
    scene.set_axes(2)
    scene.set_step_size(decimal(STEP, SECOND))
    scene.set_planet("earth")
    scene.set_collisions("contact")
    scene.set_restitution(ice_law())  # A7.23: e falls with the impact speed


def ice_spheres_and_saturns_rings(scene):
    """One ice sphere dropped on an ice floor from a few micrometres: its impacts at cm/s, each
    read against Bridges, Hatzes and Lin's law (A7.23)."""
    _ground(scene)
    _floor(scene)
    _sphere(scene, "Ice sphere", "0")
    scene.stop_at_time(decimal(STOP, SECOND))


def ice_law_beside_constant_e(scene):
    """Two ice spheres dropped from the same height on the same floor: the left one's e is the
    law, the right one's 0.4 at every impact, the pair's own restitution (A7.14)."""
    _ground(scene)
    floor = _floor(scene)
    _sphere(scene, "Speed-dependent e", "-0.1")
    constant_ball = _sphere(scene, "Constant e = 0.4", "0.1")
    scene.set_pair_restitution(constant_ball.id, floor.id, decimal(CONSTANT_E, DIMENSIONLESS))
    scene.stop_at_time(decimal(STOP_BESIDE, SECOND))


TIER7_ICE_PRESETS = [
    Preset(
        "ICE_SPHERES_AND_SATURNS_RINGS",
        "Ice spheres in Saturn's rings",
        "An ice sphere of 2.75 cm falls 1.27 µm onto ice: its first impact is 0.5 cm/s, and "
        "each rebound's e is read against Bridges, Hatzes and Lin's e = 0.32 u^(-0.24).",
        ice_spheres_and_saturns_rings,
        focus="Ice sphere",
        view="plane",
        tier=7,
    ),
    Preset(
        "ICE_LAW_BESIDE_CONSTANT_E",
        "The speed-dependent e beside e = 0.4",
        "Two ice spheres dropped from one height: the law's e falls as each impact is faster, "
        "and the constant 0.4 keeps every bounce at the same fraction, so the heights differ.",
        ice_law_beside_constant_e,
        focus="Speed-dependent e",
        view="plane",
        tier=7,
    ),
]
