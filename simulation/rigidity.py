"""A body's material and the rigid limit's bound: Tier 9's support, a component the Scene holds.

Tiers 6 to 8 move a rigid body as one: a push on one side moves the far side in the same
step, as though sound crossed it infinitely fast (A7.21). A body given a material has a speed
of sound, the bar speed from the dataset (A9.20, A9.21), and so a crossing time
tau = L / c, L its longest dimension. The rigid model then carries a declared band: after a
blow Delta v every point of a uniform bar stays within Delta v tau of the rigid motion, and
under a steady push within (2/3) a tau^2 (A9.14); for a disc or a box the bar's bound with
the longest dimension is an estimate, and said so. A body with no material is rigid by
assumption, and flagged (A7.21).

Derivation: docs/tier_notes/tier9.md, "A push takes time".
"""

import math

from engine.tier0_kinematics_scalar.quantity import Quantity, sqrt
from engine.tier6_rotation.shapes import Box, Disc, Dumbbell
from engine.tier9_oscillation import rigid_limit
from simulation.datasets.sound import SOUND

RIGID = "rigid by assumption: no speed of sound given (A7.21)"


def materials():
    """The materials a body may be given: each metal of the dataset with a bar speed."""
    return [label[: -len(", bar")] for label in SOUND.measurements if label.endswith(", bar")]


def bar_speed(material):
    """The material's bar speed as a range: the printed figure with its printed bound,
    sigma sqrt 3 for a maximum read as a rectangular distribution (A0.40, A9.21)."""
    found = SOUND[f"{material}, bar"]
    bound = found.sigma.value * math.sqrt(3.0)
    return Quantity(found.value.value, found.value.dimension, bound * (1.0 + 1e-15))


def longest(shape):
    """The longest chord of a shape: a disc's diameter, a box's diagonal, a dumbbell's
    length; the length a push crosses at most."""
    if isinstance(shape, Disc):
        return shape.radius * 2.0
    if isinstance(shape, Box):
        return sqrt(shape.width * shape.width + shape.height * shape.height)
    if isinstance(shape, Dumbbell):
        return shape.length
    raise ValueError(f"no longest chord known for {shape!r}")


def crossing(obj, material):
    """tau = L / c for a body with a shape, or a ball of a radius, and a material (A9.14):
    for the ball L is its diameter, 2 r (A4.5)."""
    length = longest(obj.shape) if obj.shape is not None else obj.radius * 2.0  # A4.5
    return rigid_limit.crossing_time(length, bar_speed(material))


def blow(obj, material, velocity_change, dt, spin_change=None):
    """A9.14, A9.20: what the rigid model leaves out of a blow that changed the body's
    velocity by `velocity_change` (a vector) and its spin by `spin_change` (rad/s, or None):
    {"material", "crossing", "band", "per_step", "rigid_within_step", "estimated"}. The band
    Delta v tau bounds how far any point strays from the rigid motion, proven for a uniform
    bar and estimated for other shapes; Delta v is the largest change of any point's
    velocity, at most |dv| + |d omega| L, since every point of the body lies within its
    longest chord L of the centre of mass (A7.5)."""
    tau = crossing(obj, material)
    speed = velocity_change.magnitude()
    if spin_change is not None:  # A7.5: a point's velocity changes by dv + d omega x r, |r| <= L
        turn = spin_change.magnitude() if hasattr(spin_change, "axes") else abs(spin_change)
        length = longest(obj.shape) if obj.shape is not None else obj.radius * 2.0
        speed = speed + turn * length
    return {
        "material": material,
        "crossing": tau,
        "band": rigid_limit.blow_bound(speed, tau),
        "per_step": tau / dt,
        "rigid_within_step": rigid_limit.rigid_within_step(tau, dt),
        "estimated": True,  # A9.14: proven for a uniform bar; a disc, a box, a dumbbell are not
    }
