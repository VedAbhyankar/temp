"""Every preset built and stepped a fixed number of times, its readings written to a JSON snapshot.

    python tools/bench/compare_runs.py write SNAPSHOT.json            snapshot every preset
    python tools/bench/compare_runs.py write SNAPSHOT.json KEY ...    only these presets
    python tools/bench/compare_runs.py --against SNAPSHOT.json        snapshot now, report every difference
    python tools/bench/compare_runs.py --against SNAPSHOT.json --out NEW.json
    python tools/bench/compare_runs.py --against SNAPSHOT.json --rewrite   after the move: old path strings rewritten as the move did

The check of a move (Phase R stage 1, docs/project/plans/architecture.md section 6): the snapshot taken
before it and the one taken after must be equal, bit for bit. Each preset runs in its own process
for isolation; the steps a preset takes are STEPS, or its entry in SLOW_STEPS when a step is slow,
fewer if the scene stops first, and the count is written beside the readings. A float is written
with its hexadecimal form, so equality is of the bits themselves. It reads
`simulation.readings`, as the sandbox does, and computes no physics.
"""

import argparse
import json
import math
import multiprocessing
import os
import re
import sys
import time

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
sys.path.insert(0, ROOT)

STEPS = 20
SLOW_STEPS = {}  # preset key -> fixed step count where a step is slow (written into the snapshot)
_ADDRESS = re.compile(r" at 0x[0-9a-fA-F]+")


def plain(value, depth=0):
    """The value as JSON-able data: floats as their hex, objects as their type and repr."""
    if depth > 40:
        return "<too deep>"
    if isinstance(value, bool) or value is None or isinstance(value, (int, str)):
        return value
    if isinstance(value, float):
        return {"float": value.hex()} if math.isfinite(value) else {"float": repr(value)}
    if isinstance(value, dict):
        return {str(k): plain(v, depth + 1) for k, v in value.items()}
    if isinstance(value, (list, tuple)):
        return [plain(v, depth + 1) for v in value]
    if isinstance(value, (set, frozenset)):
        return sorted((plain(v, depth + 1) for v in value), key=repr)
    return {"object": type(value).__name__, "repr": _ADDRESS.sub("", repr(value))}


def run_one(key):
    """One preset's readings after its fixed steps: (key, record)."""
    os.environ.setdefault("QT_QPA_PLATFORM", "offscreen")
    from simulation import presets
    from simulation.observables import readings

    started = time.time()
    try:
        scene = presets.load(presets.find_preset(key))
        wanted = SLOW_STEPS.get(key, STEPS)
        taken = 0
        while taken < wanted and not scene.stopped:
            scene.step()
            taken += 1
        record = {"steps": taken, "wanted": wanted, "snapshot": plain(readings.snapshot(scene))}
    except Exception as failure:  # a preset that cannot build is recorded, so both sides must agree
        record = {"error": f"{type(failure).__name__}: {_ADDRESS.sub('', str(failure))[:300]}"}
    record["seconds"] = round(time.time() - started, 2)
    return key, record


def take(keys=None, workers=None):
    from simulation import presets

    keys = keys or [p.key for p in presets.ALL]
    context = multiprocessing.get_context("spawn")
    done = {}
    with context.Pool(workers or max(1, (os.cpu_count() or 2) - 2), maxtasksperchild=1) as pool:
        for key, record in pool.imap_unordered(run_one, keys):
            done[key] = record
            print(f"{len(done)}/{len(keys)} {key} {record['seconds']}s", flush=True)
    return {key: done[key] for key in keys}


def differences(old, new, path=""):
    """Every place two plain values differ, as (path, old, new)."""
    if isinstance(old, dict) and isinstance(new, dict):
        for k in sorted(set(old) | set(new)):
            if k not in old or k not in new:
                yield f"{path}/{k}", old.get(k, "<absent>"), new.get(k, "<absent>")
            else:
                yield from differences(old[k], new[k], f"{path}/{k}")
    elif isinstance(old, list) and isinstance(new, list) and len(old) == len(new):
        for i, (a, b) in enumerate(zip(old, new)):
            yield from differences(a, b, f"{path}[{i}]")
    elif old != new:
        yield path, old, new


def renamed(value):
    """The value with every path string of the old layout rewritten as the move rewrites it (--rewrite):
    the one difference a move may make to a reading, in a text such as an assumption's enforcing path."""
    tools = os.path.join(ROOT, "tools")
    sys.path.insert(0, tools)
    try:
        from tools.figures_cli.split_layout import rewrite_text
    finally:
        sys.path.remove(tools)  # tools/ holds modules named like the engine's own (world.py, style.py)

    if isinstance(value, str):
        return rewrite_text(value) if "engine" in value else value
    if isinstance(value, dict):
        return {k: renamed(v) for k, v in value.items()}
    if isinstance(value, list):
        return [renamed(v) for v in value]
    return value


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("command", nargs="?", choices=["write"])
    parser.add_argument("file", nargs="?")
    parser.add_argument("keys", nargs="*")
    parser.add_argument("--against", help="a snapshot to compare the present tree with")
    parser.add_argument("--out", help="where --against writes the present snapshot")
    parser.add_argument("--rewrite", action="store_true", help="rewrite the old snapshot's path strings first")
    parser.add_argument("--workers", type=int)
    arguments = parser.parse_args(argv)
    if arguments.against:
        old = json.load(open(arguments.against))
        if arguments.rewrite:
            old = renamed(old)
        keys = [k for k in old if k != "_meta"]
        new = take(keys, arguments.workers)
        if arguments.out:
            json.dump({"_meta": {"steps": STEPS}, **new}, open(arguments.out, "w"))
        bad = 0
        for key in keys:
            for path, a, b in differences(
                {k: v for k, v in old[key].items() if k != "seconds"},
                {k: v for k, v in new[key].items() if k != "seconds"},
            ):
                bad += 1
                print(f"{key}{path}: {str(a)[:120]} -> {str(b)[:120]}")
        print(f"{len(keys)} presets, {bad} differences")
        return 1 if bad else 0
    if arguments.command == "write" and arguments.file:
        snapshot = take(arguments.keys or None, arguments.workers)
        json.dump({"_meta": {"steps": STEPS}, **snapshot}, open(arguments.file, "w"))
        print(f"wrote {len(snapshot)} presets to {arguments.file}")
        return 0
    parser.error("write FILE, or --against FILE")


if __name__ == "__main__":
    sys.exit(main())
