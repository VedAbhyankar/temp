"""The speed baseline: a bit-for-bit reference of every preset, and timings.

    python tools/benchmark.py record [--out PATH] [--jobs N] [--timeout S] [--only KEYS]
    python tools/benchmark.py check [--ref PATH] [--jobs N] [--timeout S] [--only KEYS]
    python tools/benchmark.py time [--repeat N] [--presets-only] [--groups GROUP ...]
                                   [--json PATH] [--compare PATH]

A change that makes the engine faster must not change one result. `record` runs every
preset to its stop, as tools/run_preset.py does, and writes what the sandbox would show
(simulation.readings: the snapshot, the springs and strings, the relativity, Lagrangian and
evidence readings, the gas and system report lines) with every float as its exact
float.hex(), so that two runs agree only if they agree in every bit. `check` reruns and
compares, printing each difference as key, path, expected and got, and exits 1 on any.
`time` times a fixed set of presets, best of N, and the test suite's groups from
.github/workflows/tests.yml, and prints a table; `--json` saves it, `--compare` sets it
beside an earlier file.

Nothing here computes physics: the walker reads what the engine and the simulation hold.
Presets run in separate processes (`--jobs`), each with a time limit (`--timeout`); a
preset that raises records the exception, one that runs past the limit records the limit,
and both are results `check` compares like any other.
"""

import argparse
import dataclasses
import enum
import fractions
import glob
import gzip
import hashlib
import json
import multiprocessing
import os
import platform
import re
import subprocess
import sys
import time
from collections import deque
from multiprocessing.connection import wait
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

DEFAULT_REFERENCE = ROOT / "tools" / "benchmark_reference.json.gz"
FORMAT = 1
STEP_LIMIT = 2_000_000  # tools/run_preset.py's: a run that never stops ends here
MID_STEPS = (1, 100, 1000)  # steps at which the snapshot is also recorded, if not yet stopped
DEFAULT_TIMEOUT = 300.0  # s per preset
WORKFLOW = ROOT / ".github" / "workflows" / "tests.yml"

# The presets `time` runs: one or two per physics, the slow ones among them.
TIMED_PRESETS = (
    "BALL_DROP",  # Tier 0: a line, the cheapest step
    "MERCURY_ELLIPSE",  # gravitation: one body orbiting, a long integration
    "FIGURE_EIGHT",  # gravitation: three bodies pulling one another
    "BALLS_PULL_AS_THEY_FALL",  # gravitation: bodies falling and pulling
    "SPINNING_BATON",  # rotation: a rigid body in a plane
    "STACK_RESTS",  # collision: a stack, contacts every step
    "DOMINOES_ON_ICE",  # collision: many bodies, many contacts
    "FALLING_SLINKY",  # oscillation: a chain of springs
    "MILLENNIUM_BRIDGE_CROWD",  # oscillation: the slowest of the first record
    "IDEAL_GAS_LAW",  # thermodynamics: a gas of discs
)


def read_json(path):
    """A JSON file, gzipped if its name ends in .gz."""
    path = Path(path)
    if path.suffix == ".gz":
        return json.loads(gzip.decompress(path.read_bytes()).decode("utf-8"))
    return json.loads(path.read_text(encoding="utf-8"))


def write_json(path, document, **options):
    """A JSON file, gzipped if its name ends in .gz; the gzip header holds no time, so the
    same document is the same file."""
    path, text = Path(path), json.dumps(document, **options)
    if path.suffix == ".gz":
        path.write_bytes(gzip.compress(text.encode("utf-8"), 9, mtime=0))
    else:
        path.write_text(text, encoding="utf-8")


# ---------------------------------------------------------------- the walker


class Walker:
    """Turns whatever a reading holds into JSON, every float as its float.hex().

    A float is the string "~f0x1.8p+1"; a string that itself starts with "~" gets "~s" in
    front. A Quantity is {"~q": [value, radius, dimension]}, a Vector {"~v": [components]},
    anything else with fields {"~o": type, ...fields}. `types` counts what had to be read
    by fields, so that a new kind of value shows itself in the log."""

    def __init__(self):
        self.types = {}

    def walk(self, value, depth=0):
        if value is None or isinstance(value, (bool, int)):
            return value
        if isinstance(value, float):
            return "~f" + value.hex() if value == value else "~fnan"
        if isinstance(value, str):
            return "~s" + value if value.startswith("~") else value
        if depth > 40:
            return {"~too_deep": type(value).__name__}
        name = type(value).__name__
        if name == "Quantity":
            return {
                "~q": [
                    self.walk(value.value, depth + 1),
                    self.walk(value.radius, depth + 1),
                    self.walk(value.dimension, depth + 1),
                ]
            }
        if name == "Dimension":
            return {"~dim": [self.walk(getattr(value, f), depth + 1) for f in value.__slots__]}
        if name == "Vector":
            return {"~v": [self.walk(c, depth + 1) for c in value.components]}
        if isinstance(value, dict):
            return {self.key(k, depth): self.walk(v, depth + 1) for k, v in value.items()}
        if isinstance(value, (list, tuple)):
            return [self.walk(v, depth + 1) for v in value]
        if isinstance(value, (set, frozenset)):
            return {"~set": sorted((self.walk(v, depth + 1) for v in value), key=_dump)}
        if isinstance(value, fractions.Fraction):
            return {"~r": [value.numerator, value.denominator]}
        if isinstance(value, complex):
            return {"~c": [self.walk(value.real), self.walk(value.imag)]}
        if isinstance(value, enum.Enum):
            return {"~enum": f"{name}.{value.name}"}
        if isinstance(value, bytes):
            return {"~bytes": value.hex()}
        if callable(value) and not hasattr(value, "__slots__") and not hasattr(value, "__dict__"):
            return {"~fn": getattr(value, "__qualname__", name)}
        return self.fields(value, name, depth)

    def key(self, key, depth):
        if isinstance(key, str):
            return "~s" + key if key.startswith("~") else key
        return "~k" + _dump(self.walk(key, depth + 1))

    def fields(self, value, name, depth):
        found = {}
        if dataclasses.is_dataclass(value) and not isinstance(value, type):
            found = {f.name: getattr(value, f.name) for f in dataclasses.fields(value)}
        else:
            for cls in type(value).__mro__:
                for slot in getattr(cls, "__slots__", ()):
                    if isinstance(slot, str) and hasattr(value, slot):
                        found.setdefault(slot, getattr(value, slot))
            if hasattr(value, "__dict__"):
                found.update(vars(value))
        if not found and callable(value):
            return {"~fn": getattr(value, "__qualname__", name)}
        self.types[name] = self.types.get(name, 0) + 1
        return {"~o": name} | {
            k: self.walk(v, depth + 1) for k, v in found.items() if not k.startswith("__")
        }


def _dump(value):
    return json.dumps(value, sort_keys=True)


# ------------------------------------------------------------- one preset


def collect(scene, preset, walker):
    """What the sandbox and tools/run_preset.py read of `scene` now, walked into JSON.
    A reading that raises records the exception: that is a result too."""
    from simulation import gas_readings, readings, system_readings

    asked = {
        "snapshot": lambda: readings.snapshot(scene),
        "springs": lambda: readings.springs(scene),
        "strings": lambda: readings.strings(scene),
        "relativity": lambda: readings.relativity(scene),
        "newtonian_domain": lambda: readings.newtonian_domain(scene),
        "lagrangian_systems": lambda: readings.lagrangian_systems(scene),
        "twins": lambda: readings.twins(scene),
        "clouds": lambda: readings.clouds(scene),
        "symmetries": lambda: readings.symmetries(scene),
        "evidence": lambda: readings.evidence(scene, preset),
        "gas_report": lambda: gas_readings.report_lines(scene),
        "system_report": lambda: system_readings.report_lines(scene),
        "stop_label": lambda: readings.stop_label(scene),
        "history": lambda: _history(scene, readings),
    }
    found = {}
    for name, ask in asked.items():
        try:
            found[name] = walker.walk(ask())
        except Exception as error:  # noqa: BLE001  a refusal is a result
            found[name] = {"~error": [type(error).__name__, str(error)]}
    return found


def _history(scene, readings):
    """The whole run's history, as its length and the SHA-256 of its text."""
    text = readings.history_csv(scene)
    return {"length": len(text), "sha256": hashlib.sha256(text.encode("utf-8")).hexdigest()}


def run_one(key, limit=STEP_LIMIT):
    """Run one preset to its stop and read it: the record that goes in the reference.
    Called in a process of its own."""
    from simulation import presets

    walker = Walker()
    started = time.perf_counter()
    record = {"key": key}
    try:
        preset = presets.find_preset(key)
        scene = presets.load(preset)
    except Exception as error:  # noqa: BLE001
        record["error"] = [type(error).__name__, str(error), "building"]
        return {"record": record, "wall": time.perf_counter() - started, "types": {}}
    record["start"] = collect(scene, preset, walker)
    steps, mid, failure = 0, {}, None
    try:
        while not scene.stopped and steps < limit:
            scene.step()
            steps += 1
            if steps in MID_STEPS and not scene.stopped:
                mid[str(steps)] = collect_mid(scene, walker)
    except Exception as error:  # noqa: BLE001
        failure = [type(error).__name__, str(error), steps]
    wall = time.perf_counter() - started
    record["steps"] = steps
    record["stopped"] = bool(scene.stopped)
    record["mid"] = mid
    if failure:
        record["error"] = failure
    record["end"] = collect(scene, preset, walker)
    return {"record": record, "wall": wall, "types": walker.types}


def collect_mid(scene, walker):
    from simulation import readings

    try:
        return walker.walk(readings.snapshot(scene))
    except Exception as error:  # noqa: BLE001
        return {"~error": [type(error).__name__, str(error)]}


def _worker(connection, key, limit):
    try:
        connection.send(run_one(key, limit))
    except BaseException as error:  # noqa: BLE001
        connection.send({"crash": [type(error).__name__, str(error)]})
    finally:
        connection.close()


# ---------------------------------------------------------- the process pool


def run_pool(keys, jobs, timeout, order=None, limit=STEP_LIMIT):
    """Run each key in a process of its own, `jobs` at a time, each at most `timeout`
    seconds. Returns {key: {"record", "wall", "types"} or {"timeout": s} or {"crash": ...}}.
    `order` ranks the keys, slowest first, so the long ones start early."""
    context = multiprocessing.get_context("spawn")
    pending = deque(sorted(keys, key=lambda k: -(order or {}).get(k, 0.0)))
    running, done, started_at = {}, {}, time.perf_counter()
    while pending or running:
        while pending and len(running) < jobs:
            key = pending.popleft()
            parent, child = context.Pipe(duplex=False)
            process = context.Process(target=_worker, args=(child, key, limit))
            process.start()
            child.close()
            running[key] = (process, parent, time.perf_counter())
        ready = wait([r[1] for r in running.values()], timeout=0.25)
        for key, (process, parent, began) in list(running.items()):
            if parent in ready:
                try:
                    done[key] = parent.recv()
                except EOFError:
                    process.join()
                    done[key] = {"crash": [f"exit code {process.exitcode}", ""]}
                process.join()
            elif time.perf_counter() - began > timeout:
                process.kill()
                process.join()
                done[key] = {"timeout": timeout}
            else:
                continue
            parent.close()
            del running[key]
            print(
                f"[{len(done):3}/{len(keys)}] {key:34} {_outcome(done[key])}"
                f"  ({time.perf_counter() - started_at:6.0f} s)",
                flush=True,
            )
    return done


def _outcome(result):
    if "timeout" in result:
        return f"TIMEOUT after {result['timeout']:.0f} s"
    if "crash" in result:
        return f"CRASH {result['crash'][0]}: {result['crash'][1][:60]}"
    record = result["record"]
    note = f"raised {record['error'][0]}" if "error" in record else f"{record.get('steps')} steps"
    return f"{result['wall']:8.2f} s  {note}"


# ----------------------------------------------------------- record, check


def keys_of(only):
    from simulation import presets

    every = [p.key for p in presets.ALL]
    if only in (None, []):
        return sorted(every)
    asked = [k for chunk in only for k in chunk.split(",") if k]
    unknown = [k for k in asked if k not in every]
    if unknown:
        sys.exit(f"no preset {', '.join(unknown)}")
    return sorted(set(asked))


def reference_of(done):
    """The reference's presets: the record, or the timeout or crash that stands for it."""
    return {
        key: (
            result["record"]
            if "record" in result
            else (
                {"timeout": result["timeout"]}
                if "timeout" in result
                else {"crash": result["crash"]}
            )
        )
        for key, result in sorted(done.items())
    }


def record(arguments):
    keys = keys_of(arguments.only)
    started = time.perf_counter()
    done = run_pool(keys, arguments.jobs, arguments.timeout)
    walked = {}
    for result in done.values():
        for name, count in result.get("types", {}).items():
            walked[name] = walked.get(name, 0) + count
    out = Path(arguments.out)
    presets = reference_of(done)
    if arguments.only and out.exists():  # a partial record updates the file it names
        old = read_json(out)["presets"]
        presets = dict(sorted((old | presets).items()))
    document = {
        "format": FORMAT,
        "commit": _commit(),
        "python": platform.python_version(),
        "platform": platform.platform(),
        "step_limit": STEP_LIMIT,
        "timeout": arguments.timeout,
        "note": "every float is float.hex() as '~f<hex>'; wall times are indicative, "
        "taken with several presets running at once",
        "wall": {key: round(r["wall"], 3) for key, r in sorted(done.items()) if "wall" in r},
        "presets": presets,
    }
    if arguments.only and out.exists():
        document["wall"] = read_json(out).get("wall", {}) | document["wall"]
    write_json(out, document, separators=(",", ":"))
    bad = {k: r for k, r in done.items() if "record" not in r or "error" in r["record"]}
    print(
        f"recorded {len(done)} presets in {time.perf_counter() - started:.0f} s to {out} "
        f"({out.stat().st_size / 1e6:.1f} MB)"
    )
    for key, result in sorted(bad.items()):
        print(f"  {key}: {_outcome(result)}")
    if walked:
        print("  read by fields (a type the walker does not know by name):", walked)
    return 0


def compare(expected, got, path, found):
    """Append (path, expected, got) to `found` for every place two walked values differ."""
    if type(expected) is not type(got):
        found.append((path, _short(expected), _short(got)))
    elif isinstance(expected, dict):
        if list(expected) != list(got):
            for key in expected.keys() - got.keys():
                found.append((f"{path}.{key}", "present", "absent"))
            for key in got.keys() - expected.keys():
                found.append((f"{path}.{key}", "absent", "present"))
            if expected.keys() == got.keys():
                found.append((path, f"key order {list(expected)}", f"key order {list(got)}"))
        for key in expected.keys() & got.keys():
            compare(expected[key], got[key], f"{path}.{key}", found)
    elif isinstance(expected, list):
        if len(expected) != len(got):
            found.append((f"{path}.length", len(expected), len(got)))
        for i, (a, b) in enumerate(zip(expected, got)):
            compare(a, b, f"{path}[{i}]", found)
    elif expected != got:
        found.append((path, _short(expected), _short(got)))


def _short(value):
    text = value if isinstance(value, str) else _dump(value)
    return text if len(text) <= 120 else text[:117] + "..."


def check(arguments):
    ref_path = Path(arguments.ref)
    document = read_json(ref_path)
    reference = document["presets"]
    every = keys_of(None)
    keys = keys_of(arguments.only) if arguments.only else sorted(set(every) | set(reference))
    in_code = [k for k in keys if k in every]
    started = time.perf_counter()
    done = run_pool(in_code, arguments.jobs, arguments.timeout, document.get("wall"))
    failures, mismatched = 0, 0
    for key in keys:
        if key not in reference:
            print(f"ONLY NOW  {key}: a preset the reference does not hold")
            failures += 1
            continue
        if key not in every:
            print(f"ONLY REF  {key}: a preset in the reference that no longer exists")
            failures += 1
            continue
        now = reference_of({key: done[key]})[key]
        found = []
        compare(reference[key], now, key, found)
        if found:
            mismatched += 1
            failures += len(found)
            for path, a, b in found[: arguments.show]:
                print(f"MISMATCH  {path}\n    expected {a}\n    got      {b}")
            if len(found) > arguments.show:
                print(f"  ... and {len(found) - arguments.show} more in {key}")
    seconds = time.perf_counter() - started
    if failures:
        print(
            f"FAILED: {failures} differences in {mismatched} of {len(keys)} presets ({seconds:.0f} s)"
        )
        return 1
    print(f"OK: {len(keys)} presets identical to {ref_path.name}, bit for bit ({seconds:.0f} s)")
    return 0


# ------------------------------------------------------------------- time


def workflow_groups():
    """The test groups of .github/workflows/tests.yml: {name: [pytest paths]}."""
    text = WORKFLOW.read_text(encoding="utf-8")
    found = {}
    for name, files in re.findall(r"- name: (.+)\n\s+files: (.+)", text):
        found[name.strip()] = files.split()
    return found


def match_groups(asked, groups):
    chosen = []
    for want in asked:
        hits = [name for name in groups if name == want or name.startswith(want)]
        if not hits:
            sys.exit(f"no group {want!r}; the groups are {', '.join(groups)}")
        chosen += [h for h in hits if h not in chosen]
    return chosen


def time_preset(key, repeat):
    """Best of `repeat` runs of the preset to its stop, building it each time, in seconds."""
    from simulation import presets

    preset, runs, steps = presets.find_preset(key), [], 0
    for _ in range(repeat):
        began = time.perf_counter()
        scene = presets.load(preset)
        steps = 0
        while not scene.stopped and steps < STEP_LIMIT:
            scene.step()
            steps += 1
        runs.append(time.perf_counter() - began)
    return {"best": min(runs), "runs": runs, "steps": steps}


def time_group(name, files):
    """One pass of the group's tests under pytest, as tools/test.sh runs them."""
    paths = sorted(p for pattern in files for p in glob.glob(str(ROOT / pattern)))
    environment = dict(os.environ, QT_QPA_PLATFORM="offscreen", PYTHONDONTWRITEBYTECODE="1")
    began = time.perf_counter()
    done = subprocess.run(
        [sys.executable, "-m", "pytest", "-p", "no:cacheprovider", "-q", *paths],
        cwd=ROOT,
        env=environment,
        capture_output=True,
        text=True,
    )
    tail = done.stdout.strip().splitlines()[-1:] or [""]
    return {
        "seconds": time.perf_counter() - began,
        "returncode": done.returncode,
        "summary": tail[0],
        "files": len(paths),
    }


def timings(arguments):
    results = {"python": platform.python_version(), "platform": platform.platform(), "presets": {}}
    results["commit"] = _commit()
    results["cpus"], results["load_average"] = (
        os.cpu_count(),
        os.getloadavg(),
    )  # timings read with these
    before = {}
    if arguments.compare:
        before = read_json(arguments.compare)
    if arguments.groups:  # naming groups asks for those alone
        arguments.groups_only = True
    if not arguments.groups_only:
        print(
            f"{'preset':36}{'best of ' + str(arguments.repeat):>12}{'steps':>10}{'before':>10}{'ratio':>8}"
        )
        for key in TIMED_PRESETS:
            row = results["presets"][key] = time_preset(key, arguments.repeat)
            old = before.get("presets", {}).get(key, {}).get("best")
            print(
                f"{key:36}{row['best']:11.3f}s{row['steps']:10}"
                f"{_old(old):>10}{_ratio(row['best'], old):>8}",
                flush=True,
            )
        total = sum(r["best"] for r in results["presets"].values())
        old_total = _sum_best(before)
        print(
            f"{'total':36}{total:11.3f}s{'':10}{_old(old_total):>10}{_ratio(total, old_total):>8}"
        )
    if not arguments.presets_only:
        groups = workflow_groups()
        chosen = match_groups(arguments.groups, groups) if arguments.groups else list(groups)
        results["groups"] = {}
        print(f"\n{'group':36}{'seconds':>12}{'files':>10}{'before':>10}{'ratio':>8}  result")
        for name in chosen:
            row = results["groups"][name] = time_group(name, groups[name])
            old = before.get("groups", {}).get(name, {}).get("seconds")
            print(
                f"{name:36}{row['seconds']:11.1f}s{row['files']:10}"
                f"{_old(old):>10}{_ratio(row['seconds'], old):>8}  {row['summary']}",
                flush=True,
            )
    if arguments.json:
        saved = Path(arguments.json)
        if saved.exists():  # a partial run (the groups alone) adds to the file it names
            old = read_json(saved)
            results = old | {k: v for k, v in results.items() if v or k not in old}
            for part in ("presets", "groups"):
                results[part] = old.get(part, {}) | (results.get(part) or {})
        write_json(saved, results, indent=1)
        print(f"saved {arguments.json}")
    return 0 if all(g["returncode"] == 0 for g in results.get("groups", {}).values()) else 1


def _commit():
    done = subprocess.run(
        ["git", "rev-parse", "--short", "HEAD"], cwd=ROOT, capture_output=True, text=True
    )
    return done.stdout.strip()


def _old(old):
    return "" if old is None else f"{old:.3f}s"


def _ratio(now, old):
    return "" if not old else f"{now / old:.2f}x"


def _sum_best(before):
    rows = before.get("presets", {})
    return sum(r["best"] for r in rows.values()) if rows else None


# ------------------------------------------------------------------- main


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    sub = parser.add_subparsers(dest="command", required=True)
    cpus = max(1, (os.cpu_count() or 2))
    for name in ("record", "check"):
        p = sub.add_parser(name)
        p.add_argument("--jobs", type=int, default=cpus, help="presets run at once")
        p.add_argument("--timeout", type=float, default=DEFAULT_TIMEOUT, help="s per preset")
        p.add_argument("--only", nargs="*", help="preset keys, spaces or commas between")
        if name == "record":
            p.add_argument("--out", default=str(DEFAULT_REFERENCE))
        else:
            p.add_argument("--ref", default=str(DEFAULT_REFERENCE))
            p.add_argument("--show", type=int, default=10, help="differences shown per preset")
    p = sub.add_parser("time")
    p.add_argument("--repeat", type=int, default=3, help="runs per preset; the best is kept")
    p.add_argument("--presets-only", action="store_true")
    p.add_argument("--groups-only", action="store_true")
    p.add_argument("--groups", nargs="*", default=[], help="engine simulation sandbox docs")
    p.add_argument("--json", help="save the timings to this file")
    p.add_argument("--compare", help="a file saved by --json, to set beside this run")
    arguments = parser.parse_args(argv)
    if arguments.command == "time" and arguments.groups and arguments.presets_only:
        parser.error("--groups and --presets-only exclude each other")
    return {"record": record, "check": check, "time": timings}[arguments.command](arguments)


if __name__ == "__main__":
    sys.exit(main())
