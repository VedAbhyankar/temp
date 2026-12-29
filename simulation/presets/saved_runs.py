"""Saved runs: a preset's long run, computed once and played back (decision 6 of
docs/project/plans/decisions.md).

A preset whose full run takes longer than the two minutes a preset may take (decision 6) keeps a
short live run, and ships its full run saved: the readings the sandbox shows, as plain data, in
saved/<KEY>.json, with the seed set before it was built and the content hash of the code that
made it. The sandbox plays the saved run (viz.saved_run_panel), tools/run_preset.py prints it,
and a test marked slow runs it again and checks every saved reading bit for bit
(tests/test_saved_runs.py). Every number the explainers, the notes and the book quote from such
a run is read from its file.

A saved run is recorded by record(), the same stepping as tools/run_preset.py: the preset's
scene, its stop moved to the saved run's, stepped until it stops. At each moment the preset
names, and at the end, it keeps the clock, each body's position and velocity, the system's
momentum, energy and angular momentum with their starts, and the conservation laws' verdicts,
each figure as readings.figure gives it (value and range). Every FRAME_STEPS steps it keeps a
frame, what the sandbox plays: the clock, each body's position and velocity, and the system's
energy and angular momentum, each component as [value, range].

The file is JSON, whose floats are written in Python's shortest repr and read back to the same
double, so a saved figure is the computed one bit for bit.
"""

import hashlib
import inspect
import json
import random
from pathlib import Path

from mathematics.core.quantity import SECOND, decimal
from simulation.observables import readings

PRESETS = Path(__file__).resolve().parent
SAVED = PRESETS / "saved"
ROOT = Path(__file__).resolve().parents[2]
CODE = ("mathematics", "physics", "simulation")  # the code whose content the hash covers: all that computes
FRAME_STEPS = 20  # a frame every 20 steps: every 0.1 s at the orbits' 5 ms
STEP_LIMIT = 2_000_000  # tools/run_preset.py's


class SavedRun:
    """What a preset's saved run is: its stop, `stop` (s, a decimal string, as the explainers
    quote it), the moments its readings are kept at besides every frame, `moments` (s), and
    the seed set before it is built, `seed` (the orbits draw no random number, but the seed is
    set so that a run that did would be the same)."""

    __slots__ = ("stop", "moments", "seed")

    def __init__(self, stop, moments=(), seed=0):
        self.stop, self.moments, self.seed = stop, tuple(moments), seed

    def __repr__(self):
        return f"SavedRun(stop={self.stop!r}, moments={self.moments!r}, seed={self.seed})"


SAVED_RUNS = {}  # key -> SavedRun: the runs a program's `saved "KEY"` annotation names (section 2.7); none for Tier 0


def code_files(preset):
    """The files whose content the hash covers: every Python file under mathematics/, physics/ and under
    simulation/ outside its presets, which compute; and of the presets, the preset's own module,
    preset.py and this one. Another tier's presets build other scenes and are left out, so a
    preset added elsewhere leaves a saved run made by the same code."""
    found = []
    for top in CODE:
        for path in sorted((ROOT / top).rglob("*.py")):
            if PRESETS not in path.parents:
                found.append(path)
    own = Path(inspect.getsourcefile(preset.build)).resolve()
    found += sorted({own, PRESETS / "preset.py", PRESETS / "saved_runs.py"})
    return found


def code_hash(preset):
    """The SHA-256 of code_files(preset), by path and content, in that order: two runs of a
    preset made under the same hash were made by the same code."""
    digest = hashlib.sha256()
    for path in code_files(preset):
        digest.update(path.relative_to(ROOT).as_posix().encode("utf-8") + b"\0")
        digest.update(path.read_bytes() + b"\0")
    return digest.hexdigest()


def path_of(key):
    return SAVED / f"{key}.json"


def _reading(scene, label):
    """The scene's readings now, as the sandbox shows them, as plain data."""
    snapshot = readings.snapshot(scene)
    system = snapshot["system"] or {}
    return {
        "label": label,
        "time": readings.figure(scene.time),
        "bodies": [
            {"name": body["name"], "x": body["x"], "v": body["v"]} for body in snapshot["objects"]
        ],
        "system": {
            key: system.get(key)
            for key in (
                "momentum",
                "momentum_start",
                "mechanical",
                "mechanical_start",
                "angular_momentum",
                "angular_momentum_start",
            )
        },
        "laws": [
            {
                "law": law["law"],
                "verdict": law["verdict"],
                "broken_at": law.get("broken_at"),
                "reason": law["reason"],
            }
            for law in snapshot["laws"]
        ],
    }


def _pair(found):
    """A figure as [value, range], or a vector's as one such pair per component; None stays."""
    if found is None:
        return None
    if "components" in found:
        return [[c["value"], c["radius"]] for c in found["components"]]
    return [found["value"], found["radius"]]


def _frame(scene):
    """What the sandbox plays at a frame: the clock, each body's place and velocity, the
    system's energy and angular momentum."""
    snapshot = readings.snapshot(scene)
    system = snapshot["system"] or {}
    return {
        "t": scene.time.value,
        "x": {body["name"]: _pair(body["x"]) for body in snapshot["objects"]},
        "v": {body["name"]: _pair(body["v"]) for body in snapshot["objects"]},
        "energy": _pair(system.get("mechanical")),
        "angular_momentum": _pair(system.get("angular_momentum")),
    }


def record(preset):
    """Run `preset`'s saved run from its start and return its record: {"key", "seed", "code",
    "stop", "step_size", "steps", "stopped", "frames", "moments"}, plain data."""
    from simulation import presets  # the presets import this module

    saved = preset.saved
    if saved is None:
        raise ValueError(f"{preset.key} has no saved run")
    code = code_hash(preset)  # the code as it is when the run begins
    random.seed(saved.seed)
    scene = presets.load(preset)
    scene.stop_at_time(decimal(saved.stop, SECOND))
    frames = [_frame(scene)]
    moments = []
    pending, steps = sorted(float(m) for m in saved.moments), 0
    while not scene.stopped and steps < STEP_LIMIT:
        scene.step()
        steps += 1
        while pending and scene.time.value >= pending[0] - 1e-12:  # tools/run_preset.py's rule
            moments.append(_reading(scene, f"at {pending.pop(0)} s"))
        if steps % FRAME_STEPS == 0:
            frames.append(_frame(scene))
    if steps % FRAME_STEPS:
        frames.append(_frame(scene))
    moments.append(_reading(scene, "end"))
    return {
        "key": preset.key,
        "seed": saved.seed,
        "code": code,
        "stop": saved.stop,
        "step_size": readings.figure(scene.step_size),
        "steps": steps,
        "stopped": readings.stop_label(scene),
        "frames": frames,
        "moments": moments,
    }


def write(found):
    """Save a record from record() to saved/<KEY>.json."""
    SAVED.mkdir(exist_ok=True)
    text = json.dumps(found, indent=None, separators=(",", ":"), allow_nan=True)
    path_of(found["key"]).write_text(text + "\n", encoding="utf-8")


def load(key):
    """The saved run of the preset `key`, or None where it has none saved."""
    path = path_of(key)
    if not path.exists():
        return None
    return json.loads(path.read_text(encoding="utf-8"))


def made_by_this_code(found):
    """Whether the saved run was made by the code as it is now (its content hash matches)."""
    from simulation import presets  # the presets import this module

    return found["code"] == code_hash(presets.find_preset(found["key"]))


def provenance(found):
    """The saved run's origin, in words, for the sandbox and tools/run_preset.py."""
    which = (
        "made by this code"
        if made_by_this_code(found)
        else (
            "made by code since changed: run python tools/run_preset.py "
            f"{found['key']} --record to save it again"
        )
    )
    return (
        f"saved run of {found['key']} to {found['stop']} s, {found['steps']} steps, seed "
        f"{found['seed']}, code {found['code'][:12]} ({which})"
    )


def frame_at(found, t):
    """The last saved frame at or before `t` (s)."""
    frames = found["frames"]
    low, high = 0, len(frames) - 1
    while low < high:
        middle = (low + high + 1) // 2
        if frames[middle]["t"] <= t:
            low = middle
        else:
            high = middle - 1
    return frames[low]
