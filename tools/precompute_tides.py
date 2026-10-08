"""Run a tide preset to its stop and record its tide readings, a precomputed run (decision 6).

    python tools/precompute_tides.py SPRING_AND_NEAP_TIDES --every 24
    python tools/precompute_tides.py SPRING_AND_NEAP_TIDES --step 3600 --out PATH

A run past the two-minute budget ships as this record: the preset's key, its seed (the step,
the integrator, the stop and the bodies' starting places, velocities, masses and G M's where
given (A5.43), the run's whole input, since the scene draws no random numbers) and the readings every `every` steps.
tests/test_tier5_tide_presets.py re-runs it, marked slow. --step overrides the preset's step,
for the run at another step that measures the integrator's error. It reads
simulation.tide_readings and computes no physics.
"""

import argparse
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from engine.tier0_kinematics_scalar.quantity import SECOND, decimal  # noqa: E402
from simulation import presets, tide_readings  # noqa: E402

RUNS = ROOT / "simulation" / "presets" / "runs"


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


def main():
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("key")
    parser.add_argument("--every", type=int, default=24)
    parser.add_argument("--step", default=None, help="a step in seconds, as decimal text")
    parser.add_argument("--out", default=None)
    arguments = parser.parse_args()
    found = record(arguments.key, arguments.every, arguments.step)
    out = Path(arguments.out) if arguments.out else RUNS / f"{arguments.key}.json"
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(json.dumps(found, indent=1) + "\n", encoding="utf-8")
    print(f"wrote {out}: {found['steps']} steps, {len(found['rows'])} rows")
    return 0


if __name__ == "__main__":
    sys.exit(main())
