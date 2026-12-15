"""`render FILE --out DIR` checks a program (or reads a FILE.world), runs it and renders its film: the `film`, `shot`,
`caption` and `still` statements, or one plane shot over the run. DIR gets film.mp4, stills/, run.log, README.md and a
copy of the program. Exit status: 0 written; 1 an error in the program; 2 the command line is wrong.
"""

from __future__ import annotations

import argparse
import os
import shutil
import sys
from datetime import date
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT))
sys.path.insert(0, str(ROOT / "tools"))
os.environ.setdefault("QT_QPA_PLATFORM", "offscreen")

from simulation.language import film as film_module  # noqa: E402
from simulation.language import pipeline  # noqa: E402
from simulation.language import run as R  # noqa: E402


FPS = 60  # the frame rate of a film that states none: the motion is placed between the scene's steps at each frame


class RenderError(Exception):
    """A form that cannot be rendered: a call the Scene refuses."""


def _scene_of(form):
    made = R.make_calls(form)
    if made.failed is not None:
        raise RenderError("the Scene refuses a call of the program: " + "; ".join(
            f"{e.code} {e.message}" for e in made.failed.errors))
    return made.scene


def _firing_clock(scene):
    """The clock a default film runs to: the stop watch's firing (the calculator's moment, else the middle of the
    proven window), which lies inside the last step; the scene's clock when it stops by time or no watch."""
    stop = scene.stop
    if stop is not None and hasattr(stop, "object_ids"):
        found = scene.occurrences(stop)
        if found:
            moment = found[-1].calculator
            if moment is not None:
                return float(getattr(moment, "value", moment))
            window = found[-1].window
            if window is not None:
                return 0.5 * (window.lower + window.upper)
    return scene.time.value


def _film_of(form):
    """The recorder's film for a form: its statements, or the default film over the whole run (one run of the scene
    finds where the stop is), with each plane shot's view fitted to the whole of every path, the scene's title and
    description for the cards, and the frame rate of the film's own words or, with none, FPS."""
    from viz.film import plane

    if form.film is None or not form.film.shots:
        scene = _scene_of(form)
        scene.run()
        film = film_module.film_dict(form, _firing_clock(scene))
        plane.fit_scene(scene, film)  # the run that found the stop holds every path
    else:
        film = film_module.film_dict(form, 0.0)
        if not _is_space(film):  # a space film's back end frames its own views (viz/film/space.py)
            plane.fit(lambda: _scene_of(form), film)
    if form.film is None or form.film.fps is None:
        film["fps"] = FPS
    film["title"] = form.header["title"].text
    description = form.header.get("description")
    film["subtitle"] = getattr(description, "text", None)
    return film


def _is_space(film):
    """Whether the film's shots are of the space layout, which the 3D back end (viz/film/space.py) executes."""
    return any(shot["layout"] in (film_module.SPACE, film_module.LEVELS) for shot in film["shots"])


def _with_overrides(form, film, seconds=None, fps=None, size=None):
    """The command line's film time, frame rate and size over the film's. A program with no film statements gets
    the default film, one plane shot over the whole run, with stills at 0.6 s, in the middle and 0.6 s before the end."""
    if fps is not None:
        film["fps"] = fps
    if size is not None:
        film["size"] = tuple(size)
    default = form.film is None or not form.film.shots
    if default and seconds is not None:
        film["shots"][0]["seconds"] = float(seconds)
    if default and not film["stills"]:
        total = sum(shot["seconds"] for shot in film["shots"])
        film["stills"] = [0.6, 0.5 * total, total - 0.6]  # clear of the fades at the shot's two ends
    return film


def render_form(form, out, *, program=None, command="render", seconds=None, fps=None, size=None):
    """Render the film of `form` into the directory `out`: film.mp4, stills/, run.log, README.md, and a copy of the
    program file `program` where it is given. Returns the recorder's summary dict (frames, steps, clock, stills,
    seconds, scene)."""
    import film as film_tool
    from viz.film import recorder

    out = Path(out).expanduser().resolve()
    out.mkdir(parents=True, exist_ok=True)
    if (out / "stills").exists():
        shutil.rmtree(out / "stills")
    film = _with_overrides(form, _film_of(form), seconds, fps, size)
    name = Path(program).name if program else Path(form.source.path).name
    if program and Path(program).exists():
        shutil.copyfile(program, out / name)  # the program first: the folder says what it holds
    log_file = open(out / "run.log", "w", encoding="utf-8")

    def log(text):
        print(text)
        log_file.write(text + "\n")
        log_file.flush()

    try:
        log(f"film {name}: {date.today().isoformat()}, {command}")
        if _is_space(film):
            from viz.film import bodies_space, lattice_space, levels, space, table_space

            back_end = bodies_space if bodies_space.is_bodies_film(form) else space  # charges in fixed sources
            if lattice_space.is_lattice_film(form):  # bonded particles: springs and contacts (Tier 9)
                back_end = lattice_space
            if table_space.is_table_film(form):  # wave planes on a table (Tier 14a, A14a.17)
                back_end = table_space
            if any(shot["layout"] == film_module.LEVELS for shot in film["shots"]):  # an atom's ladder (Tier 16b)
                back_end = levels
            result = back_end.record(lambda: _scene_of(form), film, out, log=log)
        else:
            result = recorder.record(lambda: _scene_of(form), film, out, log=log)
    finally:
        log_file.close()
    scene_text = f"the program's scene, {form.header['title'].text}"
    text = film_tool.readme_text(name, command, film, result, result["scene"], None, scene_text=scene_text)
    (out / "README.md").write_text(text, encoding="utf-8")
    print(f"wrote {out / 'film.mp4'}")
    return result


def run(argv) -> int:
    parser = argparse.ArgumentParser(prog="world.py render", description="Check a program and render its film (T12).")
    parser.add_argument("file", metavar="FILE", help="a program (FILE.scene) or a linked artifact (FILE.world)")
    parser.add_argument("--out", required=True, help="the directory to write the film into")
    parser.add_argument("--strict", action="store_true", help="refuse an artifact built by another engine")
    parser.add_argument("--seconds", type=float, help="the default film's length in film seconds (default 10)")
    parser.add_argument("--fps", type=int, help="the frame rate, over the program's (default 60)")
    parser.add_argument("--size", metavar="WxH", help="the frame size in pixels, over the program's")
    args = parser.parse_args(argv)
    size = tuple(int(part) for part in args.size.lower().split("x")) if args.size else None
    overrides = {"seconds": args.seconds, "fps": args.fps, "size": size}
    path = Path(args.file)
    if not path.exists():
        print(f"render: {args.file}: no such file.", file=sys.stderr)
        return 2
    command = "python " + " ".join(["tools/world.py", "render"] + list(argv))
    if path.suffix == ".world":  # the toolchain's artifact: its linked form, filmed as a program's is
        from tools.scene_tools.run import artifact_refusal
        code, artifact = artifact_refusal(path, args.strict)
        if code is not None:
            return code
        try:
            render_form(artifact.form, args.out, program=None, command=command, **overrides)
        except RenderError as refusal:
            print(f"render: {args.file}: {refusal}", file=sys.stderr)
            return 2
        return 0
    checked = pipeline.check(path.read_text(encoding="utf-8"), file=args.file, folder=path.parent)
    if checked.compiler_failed:
        print(pipeline.report_text(checked))
        return 2
    if checked.errors:
        print(pipeline.report_text(checked))
        print(pipeline.summary_text(checked))
        return 1
    if checked.form is None:
        print(f"render: {args.file}: not lowered yet: {checked.lowering}.", file=sys.stderr)
        return 2
    try:
        render_form(checked.form, args.out, program=args.file, command=command, **overrides)
    except RenderError as refusal:
        print(f"render: {args.file}: {refusal}", file=sys.stderr)
        return 2
    return 0
