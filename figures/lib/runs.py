"""A figure's numbers: a preset run, read through simulation.readings as the sandbox reads it.

Nothing here computes physics. A figure asks for snapshots of a run at chosen steps, or for a
saved run, and draws what they hold.
"""

from simulation import presets
from simulation.observables import readings


def start(key):
    """The preset `key` loaded into a fresh scene, at its start."""
    return presets.load(presets.find_preset(key))


def start_snapshot(key):
    """The preset's scene at its start (t = 0 s), as simulation.readings.snapshot reads it."""
    return readings.snapshot(start(key))


def snapshots(key, every, limit=2_000_000):
    """The snapshots (simulation.readings.snapshot) of the preset's run every `every` steps, the
    start and the stop included."""
    scene = start(key)
    taken, steps = [readings.snapshot(scene)], 0
    while not scene.stopped and steps < limit:
        scene.step()
        steps += 1
        if steps % every == 0 or scene.stopped:
            taken.append(readings.snapshot(scene))
    return taken


def body(snapshot, name):
    """The named body's entry in a snapshot."""
    for entry in snapshot["objects"]:
        if entry["name"] == name:
            return entry
    raise KeyError(name)


def field(snapshot, kind):
    """The scene's field of `kind` ("planet's pull", "uniform field") in a snapshot."""
    for entry in snapshot["environment"]["fields"]:
        if entry["kind"] == kind:
            return entry
    raise KeyError(kind)
