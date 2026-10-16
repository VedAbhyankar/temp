"""Runs cached by code hash (consolidation section 4, item 3).

A run's record is stored under .cache/runs/ with a manifest: the sha256 of every repo source
file (engine/, simulation/, viz/) that was loaded when the run ended, and the Python version.
An entry is reused only while every file in its manifest hashes the same, so touching any
source file the run depends on makes the next call recompute it.

The key is the run's name and its parameters. Environment:
    RUN_CACHE unset or 1   reuse valid entries, store the rest
    RUN_CACHE=0            compute every time, store nothing
    RUN_CACHE=verify       compute every time and compare with the stored record bit for bit;
                           a difference raises RuntimeError

Stdlib only. The data files a run opens under the repo for reading (simulation/datasets/files and
the like) are in the manifest too: they are recorded while the run executes.
"""

import builtins
import contextlib
import hashlib
import io
import json
import os
import pickle
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
STORE = ROOT / ".cache" / "runs"
PACKAGES = ("engine", "simulation", "viz")  # the repo's source packages (the manifest's scope)


def loaded_sources():
    """Every repo source file among the loaded modules, in path order."""
    found = set()
    for module in list(sys.modules.values()):
        path = getattr(module, "__file__", None)
        if not path or not path.endswith(".py"):
            continue
        resolved = Path(path).resolve()
        try:
            relative = resolved.relative_to(ROOT)
        except ValueError:
            continue
        if relative.parts and relative.parts[0] in PACKAGES:
            found.add(resolved)
    return sorted(found)


@contextlib.contextmanager
def _recording_reads(opened):
    """Adds to `opened` every file under the repo that is opened for reading while the block
    runs (the data a run reads: simulation/datasets/files and the like). The cache's own store
    is left out. builtins.open and io.open are both wrapped; pathlib's open goes through io."""
    real = builtins.open

    def recording(file, mode="r", *args, **kwargs):
        if isinstance(file, (str, os.PathLike)) and not any(c in mode for c in "wax+"):
            path = Path(os.fspath(file)).resolve()
            try:
                relative = path.relative_to(ROOT)
            except ValueError:
                relative = None
            if relative is not None and relative.parts[:1] != (".cache",) and path.is_file():
                opened.add(path)
        return real(file, mode, *args, **kwargs)

    builtins.open = recording
    io.open = recording
    try:
        yield
    finally:
        builtins.open = real
        io.open = real


def _digest(path):
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()


def _manifest(sources):
    return {str(path): _digest(path) for path in sources}


def _valid(manifest):
    for name, digest in manifest.items():
        path = Path(name)
        if not path.exists() or _digest(path) != digest:
            return False
    return True


def _entry_path(name, params):
    key = hashlib.sha256(
        json.dumps({"name": name, "params": params}, sort_keys=True, default=str).encode("utf-8")
    ).hexdigest()[:16]
    safe = "".join(c if c.isalnum() or c in "-_" else "_" for c in name)
    return STORE / f"{safe}-{key}.pkl"


def _read(path):
    if not path.exists():
        return None
    with path.open("rb") as handle:
        entry = pickle.load(handle)
    if entry["python"] != sys.version or not _valid(entry["files"]):
        return None
    return entry


def _write(path, manifest, result_bytes):
    STORE.mkdir(parents=True, exist_ok=True)
    entry = {"python": sys.version, "files": manifest, "result": result_bytes}
    temporary = path.with_suffix(".tmp")
    with temporary.open("wb") as handle:
        pickle.dump(entry, handle)
    os.replace(temporary, path)


def cached(name, params, compute, sources=None):
    """The record of run `name` with `params`: stored when valid, else computed and stored.

    compute() returns the record (picklable). sources: the source files the run depends on;
    by default, the repo's modules loaded when the run ends."""
    mode = os.environ.get("RUN_CACHE", "1")
    if mode == "0":
        return compute()
    path = _entry_path(name, params)
    stored = _read(path)
    if mode != "verify" and stored is not None:
        return pickle.loads(stored["result"])
    opened = set()
    with _recording_reads(opened):
        result = compute()
    result_bytes = pickle.dumps(result)
    if mode == "verify" and stored is not None and stored["result"] != result_bytes:
        raise RuntimeError(f"run {name} {params} differs from its cached record")
    files = list(sources) if sources is not None else sorted(set(loaded_sources()) | opened)
    _write(path, _manifest(files), result_bytes)
    return result


def _run_counting(preset):
    """presets.load, then run: (scene, reached, steps). Steps are counted by a class-level
    wrapper of Scene.step that counts only the outermost call: the event windows run a copy
    of the scene ahead inside a step, and those steps belong to the outer step. No closure is
    left on the scene, so the record pickles and copies behave."""
    from simulation import presets
    from simulation.scene import Scene

    scene = presets.load(preset)
    real_step = Scene.step
    counts = [0, 0]  # steps taken at the outer level, and the nesting depth

    def counting_step(self):
        if counts[1] == 0:
            counts[0] += 1
        counts[1] += 1
        try:
            return real_step(self)
        finally:
            counts[1] -= 1

    Scene.step = counting_step
    try:
        reached = scene.run()
    finally:
        Scene.step = real_step
    return scene, reached, counts[0]


def preset_run(preset):
    """(scene, steps): the preset's run from the cache or computed, whether or not it reached
    its stop (tools/run_preset.py reports either way)."""
    scene, _, steps = cached(f"preset {preset.key}", {}, lambda: _run_counting(preset))
    return scene, steps


def run_preset(preset):
    """The scene of `preset` after its run, from the cache or computed. Raises AssertionError
    where the run does not reach its stop, as the tests' own helper does."""
    scene, reached, _ = cached(f"preset {preset.key}", {}, lambda: _run_counting(preset))
    assert reached, f"{preset.key} never reached its stop"
    return scene
