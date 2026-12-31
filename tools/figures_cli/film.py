"""Render a film from a script: its scene and its shots in, a directory of film out.

    python tools/figures_cli/film.py tools/film_scripts/stirling.py --out ~/Desktop/renderings/2026-10-19_stirling_engine

A script is a Python file that defines PRESET = "KEY" (a preset's key; the scene is that
preset's) or build(scene) (a function of a fresh Scene, calling only the Scene's public
methods), and SHOTS: a dict with "fps", "size", "shots" (each {"layout", "clock": (from, to)
in seconds of the scene's clock, "seconds": film time}), "captions" ((film time, text) pairs)
and "stills" (film times). Nothing else is in a script: a film that needs a line of physics
has found a missing call, and the call goes into the project.

The directory gets film.mp4 (H.264, 32-bit RGB frames from viz/film/recorder.py), stills/ (a
PNG at each still's mark), run.log (the run, step by step), a copy of the script, and README.md:
the commit, the command, the scene's readings at the end, the assumptions the scene may bend
and the rule each follows here (A0.43), the labelled estimates (A0.40), and what the pictures
illustrate.

Computes no physics: every number in the README is read from the simulation's readings.
"""

import argparse
import importlib.util
import os
import shutil
import subprocess
import sys
from datetime import date
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT))
os.environ.setdefault("QT_QPA_PLATFORM", "offscreen")

from simulation import presets  # noqa: E402
from simulation.observables import film_readings, readings, system_readings
from simulation.scene import Scene  # noqa: E402
from viz.film import plane, recorder  # noqa: E402
from viz.film.layouts import LAYOUT_NOTES  # noqa: E402

DEFAULTS = {"fps": 30, "size": (1920, 1080)}


def load_script(path):
    """The script's module, loaded by its path."""
    spec = importlib.util.spec_from_file_location("film_script", path)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def scene_maker(module):
    """A function giving a fresh scene: the script's preset, or its build(scene)."""
    if hasattr(module, "PRESET"):
        preset = presets.find_preset(module.PRESET)
        return (lambda: presets.load(preset)), preset
    if hasattr(module, "build"):

        def make():
            scene = Scene()
            module.build(scene)
            return scene

        return make, None
    raise ValueError("a film script defines PRESET = 'KEY' or build(scene)")


def film_of(module):
    """The film dict the recorder takes, from the script's SHOTS."""
    if not hasattr(module, "SHOTS"):
        raise ValueError("a film script defines SHOTS")
    shots = dict(DEFAULTS, **module.SHOTS)
    film = {
        "fps": shots["fps"],
        "size": tuple(shots["size"]),
        "shots": shots["shots"],
        "captions": [tuple(c) for c in shots.get("captions", [])],
        "stills": list(shots.get("stills", [])),
    }
    for index, shot in enumerate(film["shots"]):
        if shot["layout"] not in LAYOUT_NOTES:
            raise ValueError(f"shot {index}: no layout {shot['layout']!r}")
        if shot["seconds"] <= 0:
            raise ValueError(f"shot {index}: a shot lasts a positive number of seconds")
    return film


def git_state():
    """The commit and whether the tree is clean, as read from git."""
    head = subprocess.run(["git", "rev-parse", "--short", "HEAD"], cwd=ROOT, capture_output=True,
                          text=True, check=True).stdout.strip()  # fmt: skip
    dirty = subprocess.run(["git", "status", "--porcelain"], cwd=ROOT, capture_output=True,
                           text=True, check=True).stdout.splitlines()  # fmt: skip
    return head, dirty


def _assumption_lines(scene):
    """Every assumption the scene may bend, with its rule here and whether it is bent (A0.43)."""
    rows = readings.universe(scene)
    lines = [f"Assumptions in force: {len(readings.assumptions_held())} enforced by the "
             f"engine and the simulation (readings.assumptions_held); the {len(rows)} the "
             "scene may bend, with the rule each follows here (A0.43):"]  # fmt: skip
    for row in rows:
        mark = "BENT" if row["bent"] else "ours"
        lines.append(f"- {row['id']} {row['title']}: {mark}; rule {row['rule']}")
    return lines


def _estimate_lines(scene, preset):
    """The labelled estimates: model errors (A0.40) and the comparisons with their sigma."""
    lines = []
    errors = readings.model_errors(scene)
    if not errors:
        lines.append("- model errors: none carried by the scene")
    for row in errors:
        lines.append(f"- model error {row['label']}: {row['size']['value']:.3g} ({row['basis']}); "
                     f"source {row['source']}")  # fmt: skip
    if preset is not None:
        for row in readings.evidence(scene, preset):
            if row["basis"] == "upper limit":
                continue
            sigma = "none" if row["sigma"] is None else f"{row['sigma']['value']:.3g}"
            lines.append(f"- {row['theory']} against {row['label']}: prediction "
                         f"{row['prediction']['value']:.6g}, measured {row['measured']['value']:.6g}"
                         f" ± {sigma}: {row['verdict']}")  # fmt: skip
    return lines


def readme_text(script_name, command, film, result, scene, preset, scene_text=None):
    """The README: the run's own record, every line read from the run."""
    head, dirty = git_state()
    state = "a clean tree" if not dirty else f"{len(dirty)} uncommitted paths: " + ", ".join(
        line[3:] for line in dirty)  # fmt: skip
    layouts = sorted({shot["layout"] for shot in film["shots"]})
    lines = [
        f"# Film of {preset.name if preset else script_name}",
        "",
        f"- Commit: {head} ({state})",
        f"- Command: `{command}`",
        f"- {'Program' if scene_text else 'Script'}: {script_name} (a copy in this directory)",
        f"- Scene: {scene_text or ('preset ' + preset.key if preset else 'built by build(scene)')}; stopped "
        f"{readings.stop_label(scene)}",
        f"- Film: {result['frames']} frames at {film['fps']} fps, {result['seconds']:g} s, "
        f"{film['size'][0]}x{film['size'][1]}, H.264 (libx264, crf 18) from 32-bit RGB frames "
        "(ffmpeg bgr0)",
        f"- Clock: shots run from {min(s['clock'][0] for s in film['shots']):g} s to "
        f"{result['clock']:.9g} s, {result['steps']} steps of the scene",
        "- Shots: " + "; ".join(
            f"{shot['layout']}, clock {shot['clock'][0]:g} to {shot['clock'][1]:g} s, "
            f"{shot['seconds']:g} s of film" for shot in film["shots"]),  # fmt: skip
        "- Stills: " + ", ".join(f"{t:g} s" for t, _, _ in result["stills"]) if result["stills"]
        else "- Stills: none",  # fmt: skip
        "",
        "## What the pictures show",
        "",
    ]
    for layout in layouts:
        lines += [f"- {note}" for note in LAYOUT_NOTES[layout]]
    report_rows = system_readings.report_lines(scene)
    if not report_rows:
        report_rows = film_readings.plane_end_report_lines(scene)
    lines += [
        "- The numbers in the readouts and the axes are the simulation's readings, with their units.",
        "",
        "## Readings at the end",
        "",
        "```",
        f"t = {scene.time.value:.9g} s",
        *report_rows,
        "```",
        "",
        "## Assumptions in force",
        "",
        *_assumption_lines(scene),
        "",
        "## Labelled estimates",
        "",
        *_estimate_lines(scene, preset),
        "",
    ]
    return "\n".join(lines)


def main(argv=None):
    """Render the film of the script `argv` names into --out; the exit code."""
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("script", help="a film script, e.g. tools/film_scripts/stirling.py")
    parser.add_argument("--out", required=True, help="the directory to write the film into")
    arguments = parser.parse_args(argv)
    script = Path(arguments.script).resolve()
    out = Path(arguments.out).expanduser().resolve()
    out.mkdir(parents=True, exist_ok=True)
    if (out / "stills").exists():
        shutil.rmtree(out / "stills")
    module = load_script(script)
    make, preset = scene_maker(module)
    film = film_of(module)
    plane.fit(make, film)  # a plane shot's view holds every body's whole path
    shutil.copyfile(script, out / script.name)  # the script first: the folder says what it holds
    log_file = open(out / "run.log", "w", encoding="utf-8")

    def log(text):
        print(text)
        log_file.write(text + "\n")
        log_file.flush()

    try:
        command = "python " + " ".join(sys.argv)
        log(f"film {script.name}: {date.today().isoformat()}, {command}")
        result = recorder.record(make, film, out, log=log)
    finally:
        log_file.close()
    text = readme_text(script.name, command, film, result, result["scene"], preset)
    (out / "README.md").write_text(text, encoding="utf-8")
    print(f"wrote {out / 'film.mp4'}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
