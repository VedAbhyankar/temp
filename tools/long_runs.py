"""Compute the long runs the presets of Newton's predictions read, and save them.

    python tools/long_runs.py halley        Halley's comet, 1682 to 1759 (about 8 minutes)
    python tools/long_runs.py uranus        Uranus, 1781 to 1846, and the inverse problem
    python tools/long_runs.py mercury       Mercury's perihelion over a century
    python tools/long_runs.py neptune       Le Verrier's and Adams's planets, 1690 to 1847, and
                                            the inverse problem's grid (about 30 minutes)
    python tools/long_runs.py halley_trace  the Clairaut shoot traced through Halley's elements

Each writes simulation/datasets/files/runs/<name>.json with its seed: the start, the bodies
and the steps. simulation.predictions holds the physics; this script only runs and saves.
"""

import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from simulation import neptune, predictions  # noqa: E402


def main(argv=None):
    argv = sys.argv[1:] if argv is None else argv
    for name in argv:
        module = neptune if name == "neptune" else predictions
        result = getattr(module, f"compute_{name}")()
        predictions.RUNS.mkdir(parents=True, exist_ok=True)
        path = predictions.RUNS / f"{name}.json"
        path.write_text(json.dumps(result, indent=1) + "\n", encoding="utf-8")
        print(f"wrote {path.relative_to(ROOT)}")


if __name__ == "__main__":
    main()
