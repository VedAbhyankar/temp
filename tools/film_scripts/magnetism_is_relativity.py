"""Magnetism is relativity: the film of two programs of the scene language, joined.

worlds/films/MAGNETISM_IS_RELATIVITY.scene (light slowed to 30 km/s, A13.25) and its twin
MAGNETISM_IS_RELATIVITY_OUR_C.scene (our c) state the physics, the cameras, the frames, the split and the captions;
`tools/world.py render` executes each (the space layout's back end, viz/film/space.py). This script renders both,
joins the two films into one, and prints the frame check of each run (simulation/wire_readings.frame_check) as a table.

    python tools/film_scripts/magnetism_is_relativity.py --out ~/Desktop/renderings/<date>_magnetism_is_relativity
    python tools/film_scripts/magnetism_is_relativity.py --check
"""

import argparse
import shutil
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT))

from simulation.observables import wire_readings  # noqa: E402
from simulation.language.analysis import run as language  # noqa: E402

PROGRAMS = (
    ROOT / "worlds/films/MAGNETISM_IS_RELATIVITY.scene",
    ROOT / "worlds/films/MAGNETISM_IS_RELATIVITY_OUR_C.scene",
)
FFMPEG = shutil.which("ffmpeg") or "/opt/homebrew/bin/ffmpeg"


def check(path):
    """The program run to its stop, and its frame check."""
    built = language.build(path.read_text(), file=str(path))
    if built.errors:
        raise SystemExit(f"{path.name}: {built.errors}")
    built.scene.run()
    return wire_readings.frame_check(built.scene, "Wire", "Muon")


def main():
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--out", type=Path)
    parser.add_argument("--check", action="store_true", help="print the frame checks only")
    args = parser.parse_args()
    bent, ours = (check(path) for path in PROGRAMS)
    print(wire_readings.table(bent, title="Two frames, one force: light slowed to 30 km/s"))
    print(
        wire_readings.table(
            ours, wire_readings.copper_wire(), title="Two frames, one force: our world"
        )
    )
    if args.check:
        return
    out = args.out.expanduser()
    parts = []
    for k, path in enumerate(PROGRAMS, 1):
        part = out / f"part{k}"
        subprocess.run([sys.executable, str(ROOT / "tools/world.py"), "render", str(path), "--out", str(part)],
                       check=True)  # fmt: skip
        parts.append(part / "film.mp4")
    listing = out / "parts.txt"
    listing.write_text("".join(f"file '{p.resolve()}'\n" for p in parts))
    subprocess.run([FFMPEG, "-y", "-loglevel", "error", "-f", "concat", "-safe", "0", "-i", str(listing), "-c", "copy",
                    str(out / "film.mp4")], check=True)  # fmt: skip
    print(f"film: {out / 'film.mp4'}")


if __name__ == "__main__":
    main()
