"""The split-screen film of two worlds of bonded particles at one clock (viz/film/lattice_space.py).

    python tools/lattice_split.py LEFT.scene RIGHT.scene --out DIR [--runs LEFT.json RIGHT.json]

Each program is checked and lowered; its run is read from the given run.json (a `world.py render` of that program
writes one beside its film) when the key matches, else made here. The shots, captions and stills are the right-hand
program's; each half carries its world's readings. Writes DIR/film.mp4, DIR/stills/ and DIR/README.md.
"""

import argparse
import sys
from datetime import date
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
sys.path.insert(0, str(ROOT / "tools"))

from scene_tools import render as render_tool  # noqa: E402
from simulation import lattice_readings  # noqa: E402
from simulation.language import pipeline  # noqa: E402


def main(argv=None):
    parser = argparse.ArgumentParser(prog="lattice_split.py", description=__doc__.splitlines()[0])
    parser.add_argument("left")
    parser.add_argument("right")
    parser.add_argument("--out", required=True)
    parser.add_argument("--runs", nargs=2, metavar="RUN.json")
    parser.add_argument("--title", default="One collision, two metrics: Euclid's distance against the taxicab's")
    args = parser.parse_args(argv)
    from viz.film import lattice_space, recorder
    from viz.film.space import _platform

    forms = []
    for name in (args.left, args.right):
        path = Path(name)
        checked = pipeline.check(path.read_text(encoding="utf-8"), file=name, folder=path.parent)
        if checked.errors or checked.form is None:
            print(pipeline.report_text(checked))
            return 1
        forms.append(checked.form)
    film = render_tool._film_of(forms[1])
    film["title"] = args.title
    out = Path(args.out).expanduser().resolve()
    out.mkdir(parents=True, exist_ok=True)
    _platform()
    recorder.application()
    end = lattice_space.end_clock(film)
    worlds = []
    runs = args.runs or [None, None]
    for form, run in zip(forms, runs):
        scene = render_tool._scene_of(form)
        kept = lattice_readings.run_record(scene, end, run or out / f"run_{len(worlds)}.json")
        worlds.append(lattice_space.World(lattice_space.label_of(scene), kept))
    result = lattice_space.render(worlds, film, out)
    lines = [f"# Split-screen film: {Path(args.left).name} | {Path(args.right).name}", "",
             f"- Date: {date.today().isoformat()}",
             f"- Command: `python tools/lattice_split.py {' '.join(argv or sys.argv[1:])}`",
             f"- Film: {result['frames']} frames at {film['fps']} fps, {result['seconds']:g} s, "
             f"{film['size'][0]}x{film['size'][1]}",
             f"- Clock: 0 s to {end:g} s; shots, captions and stills from {Path(args.right).name}", "",
             "Each half draws one world's run at the same clock, with its own readings: each block's momentum and "
             "spin, and the energy ledger (kinetic, stored, heat, their sum and its drift from the start).",
             "", "The numbers are the runs' readings; the glow, the bloom, the coils and the glass are pictures."]
    (out / "README.md").write_text("\n".join(lines) + "\n", encoding="utf-8")
    print(f"wrote {out / 'film.mp4'}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
