"""The frame a scene is read in: every body's motion seen from a body that moves (A2.20).

The scene steps in its own frame, which is inertial (A2.10). A frame may ride a body
with a mass, its origin at the body's centre and its axes parallel to the scene's.
There each body reads x' = x - X, v' = v - V and a' = a - A, and the first two laws
hold once the frame force -m A is counted. A frame riding a rigid body may also turn
with it (A6.13): then the centrifugal, Coriolis and Euler forces are counted too. The
verdict is checked after every step.

Derivation: docs/tier_notes/tier2.md, "A frame that accelerates"; docs/tier_notes/tier6.md,
"A frame that turns".
"""

from engine.tier0_kinematics_scalar.quantity import SECOND
from engine.tier2_dynamics import frames as moving
from engine.tier6_rotation import frames as turning


class FrameError(ValueError):
    """A body whose motion in the frame its counted forces leave unexplained."""


def observe(scene):
    """Every body with a mass as the frame reads it, one row each, in the scene's order.

    Each row: id, name, x, v, a (seen), force (the real net force), fictitious (by
    name), counted (the forces the frame counts), unexplained, holds (A2.20).
    """
    rider = scene.get_object(scene.frame["rider"])
    origin = _state(scene, rider)[:3]
    spin = _spin(rider) if scene.frame.get("turning") else None
    rows = []
    for obj in scene.objects():
        if obj.mass is None:
            continue
        x, v, a, force = _state(scene, obj)
        seen = [moving.seen(mine, its) for mine, its in zip((x, v, a), origin)]
        fictitious = {"frame": moving.frame_force(obj.mass, origin[2])}  # A2.20: -m A
        if spin is not None:  # A6.13: read along axes that turn, by the product rule
            theta, omega, alpha = spin
            seen = list(turning.motion(*seen, theta, omega, alpha))
            fictitious = turning.forces(
                obj.mass, seen[0], seen[1], turning.seen(origin[2], theta), omega, alpha
            )
            force = turning.seen(force, theta)
        counted = force
        if scene.fictitious_forces:  # A2.20: the observer counts the frame's forces
            for extra in fictitious.values():
                counted = counted + extra
        leftover = moving.unexplained(seen[2], counted, obj.mass)
        rows.append(
            {
                "id": obj.id,
                "name": obj.name,
                "x": seen[0],
                "v": seen[1],
                "a": seen[2],
                "force": force,
                "fictitious": fictitious,
                "counted": counted,
                "unexplained": leftover,
                "holds": moving.holds(leftover),  # A2.20: a' - F_counted / m holds zero
            }
        )
    return rows


def check(scene):
    """After every step, with the frame's forces counted, every body's motion in the frame
    is explained by them, or FrameError names the body (A2.20, A6.13)."""
    if scene.frame is None or not scene.fictitious_forces:
        return
    rider = scene.get_object(scene.frame["rider"]).name
    for row in observe(scene):
        if row["holds"]:
            continue
        left = (
            f"{row['name']} accelerates at {row['a']} with {row['counted']} counted on it: "
            f"{row['unexplained']} is left unexplained"
        )
        if scene.frame["turning"]:  # A6.13: the four forces of a frame that turns
            raise FrameError(f"in the frame riding {rider}, turning with it, {left} (A6.13)")
        raise FrameError(f"in the frame riding {rider}, {left} (A2.20)")  # A2.20: the verdict


def _state(scene, obj):
    """The body's place, velocity, acceleration and net force now, F = m a (A2.3), every
    force in it: named forces, fields, pulls and springs."""
    acceleration = scene.acceleration_now(obj.id)
    return obj.particle.x, obj.particle.v, acceleration, obj.mass * acceleration


def _spin(rider):
    """The rider's angle, spin and angular acceleration now, α = Σ τ (1/I) (A6.13)."""
    body = rider.particle
    total = None
    for torque in rider.torques.values():
        total = torque if total is None else total + torque
    alpha = 0.0 * body.omega * (1.0 / SECOND) if total is None else total * (1 / body.inertia)
    return body.orientation, body.omega, alpha
