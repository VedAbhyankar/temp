"""The frame a scene is read in: every body's motion seen from a body that moves (A2.20).

The scene steps in its own frame, which is inertial (A2.10). A frame may ride a body
with a mass, its origin at the body's centre and its axes parallel to the scene's.
There each body reads x' = x - X, v' = v - V and a' = a - A, and the first two laws
hold once the frame force -m A is counted. The verdict is checked after every step.

Derivation: docs/tier_notes/tier2.md, "A frame that accelerates".
"""

from engine.tier2_dynamics import closed_form
from engine.tier2_dynamics import frames as moving


class FrameError(ValueError):
    """A body whose motion in the frame its counted forces leave unexplained."""


def observe(scene):
    """Every body with a mass as the frame reads it, one row each, in the scene's order.

    Each row: id, name, x, v, a (seen), force (the real net force), fictitious (by
    name), counted (the forces the frame counts), unexplained, holds (A2.20).
    """
    rider = scene.get_object(scene.frame["rider"])
    origin = _state(scene, rider)[:3]
    rows = []
    for obj in scene.objects():
        if obj.mass is None:
            continue
        x, v, a, force = _state(scene, obj)
        seen = [moving.seen(mine, its) for mine, its in zip((x, v, a), origin)]
        fictitious = {"frame": moving.frame_force(obj.mass, origin[2])}  # A2.20: -m A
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
    is explained by them, or FrameError names the body (A2.20)."""
    if scene.frame is None or not scene.fictitious_forces:
        return
    for row in observe(scene):
        if not row["holds"]:  # A2.20: the first law's verdict in the frame
            raise FrameError(
                f"in the frame riding {scene.get_object(scene.frame['rider']).name}, "
                f"{row['name']} accelerates at {row['a']} with {row['counted']} counted on it: "
                f"{row['unexplained']} is left unexplained (A2.20)"
            )


def _state(scene, obj):
    """The body's place, velocity, acceleration and net force now, a = F (1/m) (A2.3)."""
    force = scene.net_force(obj.id)
    return obj.particle.x, obj.particle.v, closed_form.acceleration(force, obj.mass), force
