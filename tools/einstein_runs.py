"""Make EINSTEINS_RELATION's saved run: the pairs of runs from the preset's own settings and
seed, written one pair to a file, then gathered into simulation/datasets/files (decision 6).

    python tools/einstein_runs.py --first 0 --count 10 --parts DIR   run pairs 0 to 9
    python tools/einstein_runs.py --gather --parts DIR                gather every pair

Each call runs within its own few minutes; calls for other pairs run side by side.
"""

import argparse
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from simulation.einstein import STORED  # noqa: E402
from simulation.presets import tier12_einstein as preset  # noqa: E402
from simulation.scene import Scene  # noqa: E402


def system():
    scene = Scene()
    preset.einsteins_relation(scene, stored=None)
    return scene.system("Heavy disc")


def settings(s):
    light_m, r, count = s.light
    heavy_m, big = s.heavy
    return [light_m, r, count, heavy_m, big, s.size, s.temperature, s.force, s.step,
            s.settle, s.duration, s.start, s.seed]  # fmt: skip


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--first", type=int, default=0)
    parser.add_argument("--count", type=int, default=1)
    parser.add_argument("--parts", required=True)
    parser.add_argument("--gather", action="store_true")
    args = parser.parse_args()
    parts = Path(args.parts)
    parts.mkdir(parents=True, exist_ok=True)
    s = system()
    if args.gather:
        record = {"settings": settings(s), "free": [], "driven": [], "hits": []}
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


if __name__ == "__main__":
    main()
