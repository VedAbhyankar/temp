"""Compute the long runs the presets read, and the records that ship precomputed (decision 6).

    python tools/bench/long_runs.py halley        Halley's comet, 1682 to 1759 (about 8 minutes)
    python tools/bench/long_runs.py uranus        Uranus, 1781 to 1846, and the inverse problem
    python tools/bench/long_runs.py mercury       Mercury's perihelion over a century
    python tools/bench/long_runs.py neptune       Le Verrier's and Adams's planets, 1690 to 1847, and
                                            the inverse problem's grid (about 30 minutes)
    python tools/bench/long_runs.py halley_trace  the Clairaut shoot traced through Halley's elements
    python tools/bench/long_runs.py tides SPRING_AND_NEAP_TIDES --every 24
    python tools/bench/long_runs.py tides SPRING_AND_NEAP_TIDES --step 3600 --out PATH
    python tools/bench/long_runs.py einstein --first 0 --count 10 --parts DIR   run pairs 0 to 9
    python tools/bench/long_runs.py einstein --gather --parts DIR               gather every pair

Each of the first five writes simulation/datasets/files/runs/<name>.json with its seed: the start,
the bodies and the steps. simulation.predictions holds the physics; this script only runs and saves.

`tides` runs a tide preset to its stop and records its tide readings: a run past the two-minute
budget ships as this record, with the preset's key, its seed (the step, the integrator, the stop and
the bodies' starting places, velocities, masses and G M's where given (A5.43), the run's whole
input, since the scene draws no random numbers) and the readings every `every` steps. Written to
simulation/presets/runs/<KEY>.json unless --out is given. tests/test_tier5_tide_presets.py re-runs
it, marked slow. --step overrides the preset's step, for the run at another step that measures the
integrator's error. It reads simulation.tide_readings and computes no physics.

`einstein` makes EINSTEINS_RELATION's saved run: the pairs of runs from the preset's own settings
and seed, written one pair to a file, then gathered into simulation/datasets/files. Each call runs
within its own few minutes; calls for other pairs run side by side.
"""

import argparse
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT))

from mathematics.core.quantity import SECOND, decimal  # noqa: E402
from simulation.spacetime import neptune  # noqa: E402
from simulation.epistemic import predictions
from simulation import presets
from simulation.observables import tide_readings
from simulation.mixins.einstein import STORED  # noqa: E402
from simulation.presets import saved_runs  # noqa: E402
from simulation.presets import tier12_einstein as preset  # noqa: E402
from simulation.scene import Scene  # noqa: E402

TIDE_RUNS = ROOT / "simulation" / "presets" / "runs"
TIDES_DESCRIPTION = (
    "Run a tide preset to its stop and record its tide readings, a precomputed run (decision 6)."
)
EINSTEIN_DESCRIPTION = (
    "Make EINSTEINS_RELATION's saved run: the pairs of runs, gathered (decision 6)."
)


def _figure(q):
    return [q.value, q.radius]


def seed(scene):
    """The run's whole input: its step, integrator and stop, and each body's start."""
    bodies = []
    for obj in scene.objects():
        reading = scene.reading(obj.id)
        bodies.append(
            {
                "name": obj.name,
                "x": [_figure(c) for c in reading.x],
                "v": [_figure(c) for c in reading.v],
                "mass": _figure(reading.mass),
                "gm": None if reading.gm is None else _figure(reading.gm),
            }
        )
    return {
        "step": _figure(scene.step_size),
        "integrator": scene.integrator,
        "stop": _figure(scene.stop),
        "power": scene.rule("A5.3"),
        "bodies": bodies,
    }


def row(scene):
    """The tide readings now, as numbers with their radii."""
    found = tide_readings.tides_now(scene)
    out = {"t": scene.time.value}
    for name, distance, height in found["sources"]:
        out[name] = {"distance": _figure(distance), "range": _figure(height)}
    if found["combined"] is not None:
        out["cosine"] = _figure(found["cosine"])
        out["both"] = _figure(found["combined"])
    return out


def record(key, every, step=None):
    """The precomputed run of preset `key`: its seed and its readings every `every` steps."""
    scene = presets.load(presets.find_preset(key))
    if step is not None:
        scene.set_step_size(decimal(step, SECOND))
    start = seed(scene)
    rows, steps = [row(scene)], 0
    while scene.time.value < scene.stop.value:
        scene.step()
        steps += 1
        if steps % every == 0:
            rows.append(row(scene))
    if steps % every:
        rows.append(row(scene))
    return {"preset": key, "seed": start, "steps": steps, "every": every, "rows": rows}


def system():
    scene = Scene()
    preset.einsteins_relation(scene, stored=None)
    return scene.system("Heavy disc")


def settings(s):
    light_m, r, count = s.light
    heavy_m, big = s.heavy
    return [light_m, r, count, heavy_m, big, s.size, s.temperature, s.force, s.step,
            s.settle, s.duration, s.start, s.seed]  # fmt: skip


def _tides(argv):
    parser = argparse.ArgumentParser(prog="long_runs.py tides", description=TIDES_DESCRIPTION)
    parser.add_argument("key")
    parser.add_argument("--every", type=int, default=24)
    parser.add_argument("--step", default=None, help="a step in seconds, as decimal text")
    parser.add_argument("--out", default=None)
    arguments = parser.parse_args(argv)
    found = record(arguments.key, arguments.every, arguments.step)
    out = Path(arguments.out) if arguments.out else TIDE_RUNS / f"{arguments.key}.json"
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(json.dumps(found, indent=1) + "\n", encoding="utf-8")
    print(f"wrote {out}: {found['steps']} steps, {len(found['rows'])} rows")
    return 0


def _einstein(argv):
    parser = argparse.ArgumentParser(prog="long_runs.py einstein", description=EINSTEIN_DESCRIPTION)
    parser.add_argument("--first", type=int, default=0)
    parser.add_argument("--count", type=int, default=1)
    parser.add_argument("--parts", required=True)
    parser.add_argument("--gather", action="store_true")
    args = parser.parse_args(argv)
    parts = Path(args.parts)
    parts.mkdir(parents=True, exist_ok=True)
    s = system()
    if args.gather:
        record = {  # decision 6: the seed and the code's hash, as simulation/presets/saved_runs.py keeps them
            "settings": settings(s), "seed": s.seed,
            "code": saved_runs.code_hash(presets.find_preset("EINSTEINS_RELATION")),
            "free": [], "driven": [], "hits": [],
        }  # fmt: skip
        for k in range(s.pairs):
            pair = json.loads((parts / f"pair_{k:03d}.json").read_text(encoding="utf-8"))
            for key in ("free", "driven", "hits"):
                record[key].append(pair[key])
        out = STORED / f"{preset.STORED}.json"
        out.write_text(json.dumps(record, separators=(",", ":")), encoding="utf-8")
        print(f"wrote {out}")
        return
    for k in range(args.first, args.first + args.count):
        free, free_hits = s.run(k, driven=False)
        driven, driven_hits = s.run(k, driven=True)
        pair = {"free": free, "driven": driven, "hits": free_hits + driven_hits}
        (parts / f"pair_{k:03d}.json").write_text(json.dumps(pair), encoding="utf-8")
        print(k, free[-1], driven[-1], free_hits + driven_hits, flush=True)


def _legacy(argv):
    for name in argv:
        module = neptune if name == "neptune" else predictions
        result = getattr(module, f"compute_{name}")()
        predictions.RUNS.mkdir(parents=True, exist_ok=True)
        path = predictions.RUNS / f"{name}.json"
        path.write_text(json.dumps(result, indent=1) + "\n", encoding="utf-8")
        print(f"wrote {path.relative_to(ROOT)}")


def main(argv=None):
    argv = sys.argv[1:] if argv is None else argv
    if not argv or argv[0] in ("-h", "--help"):
        print(__doc__)
        return 0
    if argv[0] == "tides":
        return _tides(argv[1:])
    if argv[0] == "einstein":
        return _einstein(argv[1:])
    return _legacy(argv)


if __name__ == "__main__":
    sys.exit(main())
