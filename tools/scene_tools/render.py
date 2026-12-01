"""`render FILE.world --out DIR` (the toolchain's film target): runs a linked artifact and films it through tools/film.py's
recorder. Until the language has film statements, the shot is the default one: the "plane" layout over the run's whole
clock, 10 s of film at 30 fps, 1920 by 1080 (`--seconds`, `--fps` and `--size WxH` change them). DIR gets film.mp4, stills/
(one at the middle and one at the end of the film), run.log, a copy of the artifact and README.md, as tools/film.py writes
them. An artifact of another engine is warned of; with `--strict` it is refused (exit 2). A damaged artifact exits 2.

Standard library, simulation/language, tools/film.py and viz/film.
"""

from __future__ import annotations

import argparse
import shutil
import sys
from pathlib import Path
from types import SimpleNamespace

from scene_tools.run import artifact_refusal
from simulation.language import run as R


def shots_for(extent, clock_end: float, seconds: float, fps: int, size: tuple) -> dict:
    """The default film script of an artifact: one plane layout over the run's whole clock. `extent` is read from the
    run, so the view holds still while the bodies move."""
    return {"fps": fps, "size": size, "shots": [{"layout": "plane", "clock": (0.0, clock_end), "seconds": seconds,
                                                 "extent": extent}],
            "stills": [seconds / 2, max(seconds - 1.0 / fps, 0.0)]}


def run(argv) -> int:
    parser = argparse.ArgumentParser(prog="world.py render", description="Film a linked artifact.")
    parser.add_argument("file", metavar="FILE.world")
    parser.add_argument("--out", required=True, metavar="DIR", help="the directory to write the film into")
    parser.add_argument("--seconds", type=float, default=10.0, help="film time (default 10)")
    parser.add_argument("--fps", type=int, default=30)
    parser.add_argument("--size", default="1920x1080", metavar="WxH")
    parser.add_argument("--strict", action="store_true", help="refuse an artifact built by another engine")
    args = parser.parse_args(argv)
    path = Path(args.file)
    if not path.exists():
        print(f"render: {args.file}: no such file.", file=sys.stderr)
        return 2
    refusal = artifact_refusal(path, args.strict)
    if refusal[0] is not None:
        return refusal[0]
    artifact = refusal[1]
    import film
    from viz.film import plane, recorder

    ran = R.run(artifact.form)  # the whole run once, for the clock and the view's extent
    if not ran.ok:
        print(f"render: {args.file}: the run is refused: {ran.errors[0].message}", file=sys.stderr)
        return 1
    width, height = (int(part) for part in args.size.lower().split("x"))
    script = SimpleNamespace(SHOTS=shots_for(plane.extent_of(ran.scene), ran.scene.time.value, args.seconds, args.fps,
                                             (width, height)))

    def make():
        return R.make_calls(artifact.form).scene

    out = Path(args.out).expanduser().resolve()
    out.mkdir(parents=True, exist_ok=True)
    if (out / "stills").exists():
        shutil.rmtree(out / "stills")
    shutil.copyfile(path, out / path.name)
    film_dict = film.film_of(script)
    log_file = open(out / "run.log", "w", encoding="utf-8")

    def log(text):
        print(text)
        log_file.write(text + "\n")
        log_file.flush()

    try:
        command = "python tools/world.py render " + " ".join(argv)
        log(f"render {path.name}: {command}")
        result = recorder.record(make, film_dict, out, log=log)
    finally:
        log_file.close()
    text = film.readme_text(path.name, command, film_dict, result, result["scene"], None)
    (out / "README.md").write_text(text, encoding="utf-8")
    print(f"wrote {out / 'film.mp4'}")
    return 0
