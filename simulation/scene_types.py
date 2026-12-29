"""Lightweight Scene data records shared by `simulation/scene.py` and `simulation/observables/readings.py`.

Zero imports from `simulation/` keep reading helpers free of cycles back to `Scene`.
"""

from __future__ import annotations


class ScheduledForce:
    """At `time`, body `object_id`'s force `name` becomes `force`, or ends when `force` is None (A2.18)."""

    __slots__ = ("time", "object_id", "name", "force", "reaction")

    def __init__(self, time, object_id, name, force, reaction=False):
        self.time, self.object_id, self.name, self.force = time, object_id, name, force
        self.reaction = reaction

    def __repr__(self):
        return f"ScheduledForce({self.object_id!r}, at {self.time}, {self.name} = {self.force})"


class Watch:
    """A question asked of the motion: position, velocity, meeting, or proper time (A1.15)."""

    __slots__ = ("kind", "object_ids", "target", "axis")

    def __init__(self, kind, object_ids, target, axis=None):
        self.kind, self.object_ids, self.target = kind, tuple(object_ids), target
        self.axis = axis

    def __repr__(self):
        along = "" if self.axis is None else f", axis {self.axis}"
        return f"Watch({self.kind!r}, {self.object_ids}, {self.target}{along})"
