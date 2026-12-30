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

from simulation.language.lowering import film as film_module  # noqa: E402
from simulation.language import pipeline  # noqa: E402
from simulation.language.analysis import run as R  # noqa: E402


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
        has_field_or_gen = bool(
            getattr(scene, "_general_solvers", None)
            or getattr(scene, "_field_worlds", None)
            or getattr(scene, "_equation_worlds", None)
        )
        lag_comp = scene.lagrangian_component() if hasattr(scene, "lagrangian_component") else None
        has_lag = bool(getattr(lag_comp, "records", None)) if lag_comp is not None else False
        has_bodies = bool(getattr(scene, "_bodies", None)) or has_lag
        if has_field_or_gen and not has_bodies:
            for sh in film["shots"]:
                sh["layout"] = "field cinema"
        else:
            plane.fit_scene(scene, film)  # the run that found the stop holds every path
    else:
        film = film_module.film_dict(form, 0.0)
        if not _is_space(film) and not _is_field3d(film):  # 3D back ends frame their own views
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


def _is_field3d(film):
    """Whether the film's shots use the 3D OpenGL field-surface renderer (viz/film/mesh_cinema.py)."""
    return any(shot["layout"] == film_module.FIELD3D for shot in film["shots"])


def _with_overrides(form, film, seconds=None, fps=None, size=None):
    """The command line's film time, frame rate and size over the film's. Stills are written only when requested."""
    if fps is not None:
        film["fps"] = fps
    if size is not None:
        film["size"] = tuple(size)
    default = form.film is None or not form.film.shots
    if default and seconds is not None:
        film["shots"][0]["seconds"] = float(seconds)
    return film


def _back_end(form, film):
    """The module that renders the film of `form`: its record(make_scene, film, out, log) writes film.mp4."""
    from viz.film import recorder

    if _is_field3d(film):
        from viz.film import mesh_cinema

        return mesh_cinema
    if not _is_space(film):
        return recorder
    from viz.film import bodies_space, lattice_space, levels, space, table_space

    back_end = bodies_space if bodies_space.is_bodies_film(form) else space  # charges in fixed sources
    if lattice_space.is_lattice_film(form):  # bonded particles: springs and contacts (Tier 9)
        back_end = lattice_space
    if table_space.is_table_film(form):  # wave planes on a table (Tier 14a, A14a.17)
        back_end = table_space
    if any(shot["layout"] == film_module.LEVELS for shot in film["shots"]):  # an atom's ladder (Tier 16b)
        back_end = levels
    return back_end


def _split_worlds(film):
    """The two programs of a film's `split world FILE | world FILE` line, or None. A later shot keeps the pair; a
    film splits one pair."""
    pairs = [shot["view"]["worlds"] for shot in film["shots"] if (shot.get("view") or {}).get("worlds")]
    if not pairs:
        return None
    if any(pair != pairs[0] for pair in pairs):
        raise RenderError("a film splits one pair of worlds; its shots name two pairs")
    return pairs[0]


def _render_split(form, film, pair, out, log):
    """Each program of the pair rendered by its own back end on this film's shots at half the width (its own
    captions, its run kept in out/left or out/right), then the halves composed side by side (viz/film/split.py)."""
    from viz.film import recorder, split

    folder = Path(form.source.path).parent
    halves = []
    recorder.INTERMEDIATE = True
    try:
        for side, file in zip(("left", "right"), pair):
            path = folder / file
            if not path.exists():
                raise RenderError(f"split world {file}: no such program beside {Path(form.source.path).name}")
            checked = pipeline.check(path.read_text(encoding="utf-8"), file=str(path), folder=path.parent)
            if checked.errors or checked.form is None:
                raise RenderError(f"split world {file}: the program does not check:\n" + pipeline.report_text(checked))
            twin = checked.form
            half = split.side_film(film, film_module.film_dict(twin, 0.0)["captions"])
            side_out = out / side
            side_out.mkdir(parents=True, exist_ok=True)
            log(f"split: the {side} half, {file}")
            _back_end(twin, half).record(lambda twin=twin: _scene_of(twin), half, side_out, log=log)
            halves.append(side_out / "film.mp4")
    finally:
        recorder.INTERMEDIATE = False
    result = split.compose(halves, film, out, log=log)
    for path in halves:
        path.unlink()
        if (path.parent / "stills").exists():
            shutil.rmtree(path.parent / "stills")
    result.update({"clock": max(shot["clock"][1] for shot in film["shots"]), "scene": None})
    return result


def _split_readme(name, command, film, result, pair):
    width, height = film["size"]
    return "\n".join([
        f"# Split film: {pair[0]} | {pair[1]}", "",
        f"- Program: `{name}` (its `split world` line)",
        f"- Date: {date.today().isoformat()}",
        f"- Command: `{command}`",
        f"- Film: {result['frames']} frames at {film['fps']} fps, {result['seconds']:g} s, {width}x{height}",
        f"- Clock: 0 s to {result['clock']:g} s, one clock for both halves", "",
        "Each half is its own program, drawn by its own back end on the split program's shots, with its own readings "
        "and its own captions. The runs are kept in left/ and right/.", ""])


def _computed_table(form, film):
    """The back end's rows of what each element of the picture is computed from and what is a picture: its COMPUTED
    list, the `seen` view's where a shot has one."""
    if any((shot.get("view") or {}).get("seen") for shot in film["shots"]):
        from viz.film import seen

        return seen.COMPUTED
    module = _back_end(form, film)
    return getattr(module, "COMPUTED", None)


def render_form(form, out, *, program=None, command="render", seconds=None, fps=None, size=None, audio=False):
    """Render the film of `form` into the directory `out`: film.mp4, stills/, run.log, README.md, and a copy of the
    program file `program` where it is given. Returns the recorder's summary dict (frames, steps, clock, stills,
    seconds, scene)."""
    from tools.figures_cli import film as film_tool
    from simulation.observables import audio as audio_mod

    out = Path(out).expanduser().resolve()
    out.mkdir(parents=True, exist_ok=True)
    if (out / "stills").exists():
        shutil.rmtree(out / "stills")
    film = _with_overrides(form, _film_of(form), seconds, fps, size)
    if program and Path(program).is_file():
        film["source_text"] = Path(program).read_text(encoding="utf-8")
        film["source_file"] = str(program)
    # Automatically export & mux exact physical acoustic microphone WAV when present, or sonify on --audio
    pre_scene = _scene_of(form)
    has_mic = any(
        getattr(gs, "kind", "") in ("microphone", "acoustic_box", "acoustic_3d")
        for gs in (getattr(pre_scene, "_general_solvers", None) or {}).values()
    )
    if audio or has_mic:
        from viz.film import mesh_cinema as mc_mod, recorder as rec_mod

        if _is_field3d(film):
            lead_s = float(mc_mod.TITLE_SECONDS) if film.get("title") else 0.0
            tail_s = float(mc_mod.END_SECONDS) if film.get("title") else 0.0
        else:
            lead_s = float(rec_mod.TITLE_SECONDS) if film.get("title") else 0.0
            tail_s = float(rec_mod.END_SECONDS) if film.get("title") else 0.0
        shot_dur = sum(float(sh["seconds"]) for sh in film["shots"])
        wav_path = None
        # Fast C99 microphone trace extraction for high-resolution acoustic grids (nx >= 48)
        hi_res_ac = any(
            getattr(gs, "kind", "") == "acoustic_box"
            and max(int(getattr(gs.solver, "nx", 0)), int(getattr(gs.solver, "ny", 0))) >= 48
            for gs in (getattr(pre_scene, "_general_solvers", None) or {}).values()
        )
        if has_mic and hi_res_ac and film.get("source_text"):
            from simulation.api.engineering import run_pde_c99_snapshots

            sres = run_pde_c99_snapshots(film["source_text"], target_frames=16, file=str(film.get("source_file", "ac.scene")))
            if sres.get("ok") and len(sres.get("mic_pressures") or ()) >= 8:
                sr = 44100
                samples = audio_mod.resample_signal(
                    sres["mic_times"], sres["mic_pressures"], sample_rate=sr, duration=shot_dur
                )
                lead_n = max(0, int(round(lead_s * sr)))
                tail_n = max(0, int(round(tail_s * sr)))
                wav_path = audio_mod.write_wav(
                    out / "soundtrack.wav", [0.0] * lead_n + samples + [0.0] * tail_n, sample_rate=sr
                )
        if wav_path is None:
            end_clock = max(float(shot["clock"][1]) for shot in film["shots"])
            while pre_scene.time.value < end_clock - 1e-15 * max(end_clock, 1e-300) and not pre_scene.stopped:
                pre_scene.step()
            if has_mic:
                wav_path = audio_mod.export_scene_microphone_wav(
                    pre_scene,
                    out / "soundtrack.wav",
                    duration=shot_dur,
                    lead_silence=lead_s,
                    tail_silence=tail_s,
                )
            if wav_path is None and audio:
                wav_path = audio_mod.sonify_shots(
                    pre_scene,
                    film["shots"],
                    out / "soundtrack.wav",
                    fps=int(film["fps"]),
                    lead_silence=lead_s,
                    tail_silence=tail_s,
                )
        if wav_path is not None:
            film["audio"] = str(wav_path)
    elif (out / "soundtrack.wav").exists():
        (out / "soundtrack.wav").unlink()
    name = Path(program).name if program else Path(form.source.path).name
    if program and Path(program).exists():
        dst = out / name
        if Path(program).resolve() != dst.resolve():
            shutil.copyfile(program, dst)  # the program first: the folder says what it holds
    log_file = open(out / "run.log", "w", encoding="utf-8")

    def log(text):
        print(text)
        log_file.write(text + "\n")
        log_file.flush()

    try:
        log(f"film {name}: {date.today().isoformat()}, {command}")
        pair = _split_worlds(film)
        if pair is not None:  # two programs side by side at one clock (viz/film/split.py)
            result = _render_split(form, film, pair, out, log)
        else:
            result = _back_end(form, film).record(lambda: _scene_of(form), film, out, log=log)
    finally:
        log_file.close()
    if pair is not None:
        (out / "README.md").write_text(_split_readme(name, command, film, result, pair), encoding="utf-8")
        print(f"wrote {out / 'film.mp4'}")
        return result
    if program and Path(program).is_file() and not os.environ.get("PE_INSIDE_SOLVE_AND_BUNDLE"):
        from simulation.api.exec_bundle import solve_and_bundle

        prog_path = Path(program)
        solve_and_bundle(
            prog_path.read_text(encoding="utf-8"),
            out,
            file=str(prog_path),
            folder=prog_path.parent,
            video=False,
            verbose=True,
        )
    scene_text = f"the program's scene, {form.header['title'].text}"
    text = film_tool.readme_text(name, command, film, result, result["scene"], None, scene_text=scene_text)
    table = _computed_table(form, film)
    if table:
        text = text.rstrip("\n") + "\n\n## What is computed and what is a picture\n\n| Element | Source |\n|---|---|\n" + "".join(
            f"| {element} | {source} |\n" for element, source in table)
    if (out / "manifest.json").is_file():
        text = text.rstrip("\n") + (
            "\n\n## Unified Verbose Stage Bundle\n\n"
            "- `00_source.scene` .. `08_solution.json`: every compiler and solver stage artifact\n"
            "- `phase.svg`: mandatory directed phase-space diagram\n"
            "- `trajectory.csv` & `video_input.json`: exact sampled frames used to render video\n"
            "- `player.html`: zero-server interactive player and stage inspector\n"
            "- `manifest.json`: complete machine-readable bundle index\n"
        )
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
    parser.add_argument("--audio", action="store_true", help="synthesize and mux a physics-driven PCM soundtrack")
    args = parser.parse_args(argv)
    size = tuple(int(part) for part in args.size.lower().split("x")) if args.size else None
    overrides = {"seconds": args.seconds, "fps": args.fps, "size": size, "audio": args.audio}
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
