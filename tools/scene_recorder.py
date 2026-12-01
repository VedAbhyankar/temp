"""The recording proxy of the writer, moved here for the parity run (language_spec.md Q6, M5, M8).

A preset's build function is given a Recorder in place of a Scene: each public call is made on the real Scene, and
recorded with its arguments, its result and the Scene's time then. Recorder(scene).calls is the list of the calls in
the order made; the proxy's own scene is Recorder.scene. The Scene keeps no record of its public calls, so this is
the only way to read a preset's calls as data.

The present writer (simulation/language/program.py) keeps its own copy until the switch (M8), which deletes it.
Standard library and the simulation's own modules only.
"""

from __future__ import annotations


class Recorder:
    """A proxy around a Scene: each public call is made on the Scene, and recorded as (name, args, kwargs, result, time)."""

    def __init__(self, scene):
        self.scene = scene
        self.calls: list = []

    def __getattr__(self, name):
        attribute = getattr(self.scene, name)
        if not callable(attribute) or name.startswith("_"):
            return attribute

        def call(*args, **kwargs):
            clock = self.scene.time
            result = attribute(*args, **kwargs)
            self.calls.append((name, args, kwargs, result, clock))
            return result

        return call


def record_build(preset, scene):
    """The preset's calls, recorded on the given Scene by its build function; returns the Recorder (its scene is
    the built Scene, its calls the record)."""
    recorder = Recorder(scene)
    preset.build(recorder)
    return recorder
