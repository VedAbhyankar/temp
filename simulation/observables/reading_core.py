"""Leaf reading primitives shared across `readings`, `handedness`, and `system_readings`.

Depends on `mathematics.vector` alone so domain reading modules stay strictly acyclic.
"""

from __future__ import annotations

from mathematics.geometry.vector import Vector
from simulation.state_cache import state_cached


@state_cached
def _readings_now(scene):
    """Every body's reading at this state, read once for all bodies."""
    shared, found = {"fixed": True}, {}
    for obj in scene.objects():
        try:
            found[obj.id] = scene.reading(obj.id, shared)
        except Exception as failure:
            found[obj.id] = failure
    return found


def reading_of(scene, object_id):
    """The body's reading now (Scene.reading), taken once for each state of the scene."""
    found = _readings_now(scene)[object_id]
    if isinstance(found, Exception):
        raise found
    return found


def figure(value, norm=None):
    """A quantity as plain data {"value", "radius", "unit"}, or a vector with per-component ranges."""
    if isinstance(value, Vector):
        size = value.magnitude() if norm is None else norm.length(value)
        return {
            "unit": str(value.dimension),
            "axes": value.axes,
            "components": [{"value": c.value, "radius": c.radius} for c in value],
            "magnitude": figure(size),
        }
    return {"value": value.value, "radius": value.radius, "unit": str(value.dimension)}
