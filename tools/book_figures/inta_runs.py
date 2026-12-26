"""Run Interlude A's world and record its answers for the interlude's text and figures.

`worlds/book/STEPPED_FALL.scene` lets a ball go from rest 100 m up in the Earth's pull, stepped every millisecond
on the general solver with every number carried as a proven range. This script runs it, reads each answer's value
and the two ends of its range, and writes them, with the planet's figures the check needs, to
`tools/book_figures/inta_runs.json`, which `inta.py` reads.

    python3 tools/book_figures/inta_runs.py
"""

import json
import sys
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT))
sys.path.insert(0, str(ROOT / "tools"))

from physics.gravitation import units  # noqa: E402
from scene_tools import run as world_run  # noqa: E402

OUT = Path(__file__).with_name("inta_runs.json")
WORLD = ROOT / "worlds" / "book" / "STEPPED_FALL.scene"


def main():
    start = time.time()
    outcome = world_run.execute(WORLD.read_text(), file=str(WORLD), folder=WORLD.parent)
    if outcome.status != 0:
        raise SystemExit(f"{WORLD.name} did not run: {outcome.text}")
    answers = {}
    for answer in outcome.answered:
        q = answer.value
        answers[answer.name] = {"value": q.value, "lower": q.lower, "upper": q.upper, "label": answer.label}
    record = {
        "world": "worlds/book/STEPPED_FALL.scene",
        "step_s": 0.001,
        "height_m": 100.0,
        "seconds": round(time.time() - start, 1),
        "GM": units.EARTH_GM.value,
        "R": units.EARTH_RADIUS.value,
        "answers": answers,
    }
    OUT.write_text(json.dumps(record, indent=1) + "\n")
    print(f"wrote {OUT} in {record['seconds']} s")


if __name__ == "__main__":
    main()
