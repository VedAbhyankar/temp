"""The program sweep: every program of worlds/ and every corpus program behind a preset of Tiers 8 to 15, opened in the
sandbox as a person opens it (File > Open program), played, and run to its stop.

    python tools/language/program_sweep.py list                          the programs, numbered
    python tools/language/program_sweep.py run [--part I/N] [--only TEXT] [--json FILE] [--shots DIR]
    python tools/language/program_sweep.py table FILE.json ... [--out docs/lab/program_sweep.md]

Offscreen (QT_QPA_PLATFORM=offscreen), each program opens in viz's SandboxWindow with its preview run in a thread, as
the app runs it. The sweep then records, for each program:

  - an error, if opening, playing or running it raises, or the window shows a failure;
  - the view the program opens in (the fit before Play), and the bodies' path to the stop drawn in it: the share of
    the view's width or height the path spans (fill), and whether every place on it lies in the view;
  - the default speed the window chose, the run's simulated length, the pace Play kept over PLAY_S seconds of wall
    time, and the wall time the whole run takes at that pace;
  - the frames of that play over 33 ms and twice the median (stalls);
  - one picture of the window at the stop (DIR/KEY.png; ~/Desktop/renderings/program_sweep/ by default).

A part runs under three minutes: `--part 3/12` takes the programs 3, 15, 27, ... of the list. The rows go to a JSON
file of the part, and `table` joins the parts into docs/lab/program_sweep.md. Nothing is computed here but timings and
pixel places read from the views; the window reads the Scene.
"""

import argparse
import json
import os
import signal
import statistics
import sys
import threading
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT))
os.environ.setdefault("QT_QPA_PLATFORM", "offscreen")

WORLDS = ("tier0", "tier1", "tier2", "tier3", "tier4", "tier5", "tier6", "tier7", "action", "action/catalog", "examples")
CORPUS_TIERS = ("8", "9", "10", "11a", "11b", "11c", "11d", "12", "13a", "13b",
                "14a", "14b", "14c", "14d", "14e", "15a", "15b", "15c", "15d")  # fmt: skip
SIZE = (1440, 860)
PLAY_S = 1.2  # s of wall time that Play is watched for
RUN_LIMIT_S = 20  # s: a run to the stop that takes longer is cut there
LEAST_FILL = 0.25  # the motion spans at least this share of the view's width or height
SHOTS = Path.home() / "Desktop" / "renderings" / "program_sweep"
DEFAULT_OUT = ROOT / "docs" / "lab" / "program_sweep.md"


def programs():
    """[(group, path)]: worlds/ by folder, then the corpus programs of the presets of Tiers 8 to 15."""
    from simulation import presets

    found = []
    for folder in WORLDS:
        found += [(f"worlds/{folder}", path) for path in sorted((ROOT / "worlds" / folder).glob("*.scene"))]
    tiers = {p.key: str(p.tier) for p in presets.ALL}
    for tier in CORPUS_TIERS:
        for path in sorted((ROOT / "tests" / "language" / "corpus" / f"tier{tier}").glob("*.scene")):
            if tiers.get(path.stem) == tier:
                found.append((f"corpus/tier{tier}", path))
    return found


class Cut(BaseException):  # not an Exception: the window catches those from a step
    pass


def _cut(signum, frame):
    raise Cut()


def wait_for_preview(app, window, limit=60.0):
    end = time.perf_counter() + limit
    while time.perf_counter() < end:
        app.processEvents()
        if not window.preview_pending and not any(t.name == "preview" and t.is_alive() for t in threading.enumerate()):
            break
        time.sleep(0.01)
    app.processEvents()


def _trace_points(scene):
    """Every place each moving body took, and each rider of a prescribed path, as tuples of its first (up to three)
    axes."""
    points = []
    for body in scene.objects():
        if getattr(body, "static", False):
            continue
        trace = scene.trace(body.id)
        axes = min(scene.axes, 3)
        columns = [list(trace.column("x", axis)) for axis in range(axes)]
        if columns and columns[0]:
            stride = max(1, len(columns[0]) // 400)
            points += [tuple(c[i] for c in columns) for i in range(0, len(columns[0]), stride)]
    from simulation.mixins import prescribed

    for entry in scene.prescribed_paths().values():  # a rider on a prescribed path is no body and keeps no trace
        if not entry.still:
            places = prescribed.trace(scene, entry)
            stride = max(1, len(places) // 400)
            points += [tuple(place[:3]) for place in places[::stride]]
    return points


def _projector(window):
    """(a function from a place to a pixel, width, height) of the view as fitted now; None where no view of places
    is shown."""
    view = window.scene_view()
    if view is window.track:
        from viz.views.track_view import MARGIN

        low, high = view.visible_range()
        length = view.height() if view.vertical else view.width()
        inner = view._length()
        return (lambda p: (MARGIN + (p[0] - low) / (high - low) * inner, 0.0)), length, 0
    if view in (window.plane, window.solid) and hasattr(view, "projection"):
        projection = view.projection()
        width, height = view._drawn_width(), view.height()
        if view is window.plane:
            return (lambda p: projection.to_screen(p[0], p[1] if len(p) > 1 else 0.0)), width, height
        return (lambda p: projection.to_screen(*(tuple(p) + (0.0, 0.0))[:3])[:2]), width, height
    return None


def _measure_fill(project, width, height, points):
    """(fill, in view); the fill is None where nothing moves (no body, or a path within one pixel: a spectrum, a
    field, a block that holds), since it measures a motion."""
    if not points:
        return None, None
    pixels = [project(p) for p in points]
    xs, ys = [p[0] for p in pixels], [p[1] for p in pixels]
    fill = (max(xs) - min(xs)) / width if width else 0.0
    if height:
        fill = max(fill, (max(ys) - min(ys)) / height)
    if max(xs) - min(xs) < 1.0 and max(ys) - min(ys) < 1.0:  # the path spans less than a pixel: nothing moves
        fill = None
    inside = all(-1.0 <= x <= width + 1.0 for x in xs) and (not height or all(-1.0 <= y <= height + 1.0 for y in ys))
    return fill, inside


def sweep_one(app, window, group, path, shots):
    from simulation.observables import readings

    row = {"group": group, "program": path.stem, "path": str(path.relative_to(ROOT)), "error": ""}
    window.last_error = ""
    opened = window.open_program(path)
    if not opened:
        row["error"] = window.last_error or "did not open"
        return row
    wait_for_preview(app, window)
    row["view"] = type(window.scene_view()).__name__.replace("View", "").lower()
    row["axes"] = window.scene.axes
    row["duration"] = window.horizon if window.scene.stop is not None else None
    row["speed"] = window.speed
    row["speed_text"] = window.time_bar.speed.currentText()
    projector = _projector(window)

    ticks, frame_ms = [], []
    window._timer.timeout.connect(lambda: ticks.append(1))
    t0 = window.shown_time()
    window.play()
    started, seen = time.perf_counter(), 0
    while time.perf_counter() - started < PLAY_S and window.playing:
        began = time.thread_time()
        app.processEvents()
        if len(ticks) > seen:
            seen = len(ticks)
            frame_ms.append((time.thread_time() - began) * 1000.0)
        else:
            time.sleep(0.001)
    wall = time.perf_counter() - started
    advanced = abs(window.shown_time() - t0)
    ended = not window.playing
    window._timer.timeout.disconnect()
    window._timer.timeout.connect(window._tick)
    window.pause()
    median = statistics.median(frame_ms) if frame_ms else 0.0
    row["stalls"] = sum(1 for ms in frame_ms if ms > 33.0 and ms > 2.0 * median)
    row["frames"] = len(frame_ms)
    row["pace"] = advanced / wall if wall else 0.0
    if row["duration"]:
        row["wall_s"] = wall if ended else (row["duration"] / row["pace"] if row["pace"] > 0 else float("inf"))
    else:
        row["wall_s"] = None
    if window.last_error:
        row["error"] = window.last_error

    record = window.preview_record
    if window.scene.stop is not None and record is not None and record.scene.stopped and not window.scene.stopped:
        # the preview run is the scene's own future, stepped to the stop in its thread: shown, it is the live scene
        # at the stop, with no second run of the engine
        window._drop_playhead()
        window.scene = record.scene
        window.refresh()
        row["stopped"] = bool(window.scene.stopped)
    elif window.scene.stop is not None and not window.scene.stopped:
        row["note"] = "no preview run" if record is None else "the preview stopped short of the stop"
        signal.alarm(RUN_LIMIT_S)
        try:
            window.run_to_stop()
            row["stopped"] = bool(window.scene.stopped)
        except Cut:
            row["stopped"] = False
            row["error"] = row["error"] or f"run to stop cut after {RUN_LIMIT_S} s"
        finally:
            signal.alarm(0)
    else:
        row["stopped"] = bool(window.scene.stopped)
    if window.last_error and not row["error"]:
        row["error"] = window.last_error
    row["t_end"] = readings.figure(window.scene.time)["value"]
    if projector is not None:
        project, width, height = projector
        row["fill"], row["in_view"] = _measure_fill(project, width, height, _trace_points(window.scene))
    else:
        row["fill"], row["in_view"] = None, None
    app.processEvents()
    if shots:
        shots.mkdir(parents=True, exist_ok=True)
        window.grab().save(str(shots / f"{path.stem}.png"))
    return row


def faults(row):
    found = []
    if row.get("error"):
        found.append("error")
    if row.get("fill") is not None and row["fill"] < LEAST_FILL:
        found.append("small")
    if row.get("in_view") is False:
        found.append("leaves-view")
    wall = row.get("wall_s")
    if wall is not None and not 2.0 <= wall <= 40.0:
        found.append("too-slow" if wall > 40.0 else "too-fast")
    if row.get("stalls", 0) > 3:
        found.append("stalls")
    if row.get("duration") and row.get("stopped") is False:
        found.append("no-stop")
    return found


def run(args):
    from PySide6 import QtWidgets

    app = QtWidgets.QApplication.instance() or QtWidgets.QApplication([sys.argv[0]])
    from viz.app import SandboxWindow
    from viz.chrome.paper import use_paper

    use_paper(app)
    SandboxWindow.previews_in_background()

    def fresh_window():
        made = SandboxWindow()
        made.resize(*SIZE)
        made.show()
        return made

    window = fresh_window()
    signal.signal(signal.SIGALRM, _cut)
    items = programs()
    if args.only:
        items = [item for item in items if args.only in str(item[1])]
    if args.part:
        index, parts = (int(n) for n in args.part.split("/"))
        items = items[index - 1::parts]
    shots = Path(args.shots) if args.shots else SHOTS
    rows = []
    if args.json and Path(args.json).exists():  # a part goes on where its last call stopped
        rows = json.loads(Path(args.json).read_text(encoding="utf-8"))
        done = {row["path"] for row in rows}
        items = [item for item in items if str(item[1].relative_to(ROOT)) not in done]
    for group, path in items:
        began = time.perf_counter()
        try:
            row = sweep_one(app, window, group, path, shots)
        except Exception as failure:  # noqa: BLE001 - a program the sweep cannot play is a row of its own
            signal.alarm(0)
            row = {"group": group, "program": path.stem, "path": str(path.relative_to(ROOT)),
                   "error": f"{type(failure).__name__}: {failure}"}  # fmt: skip
        if row.get("error") and ("view" not in row or row["error"].startswith("run to stop cut")):
            # a run cut by the alarm, or a raise, stops the window inside a step and leaves its scene half stepped
            # (every later program raised IndexError): the next program opens in a new window
            window.close()
            window = fresh_window()
        row["faults"] = faults(row)
        row["sweep_s"] = round(time.perf_counter() - began, 1)
        rows.append(row)
        if args.json:  # each row as it comes: a part cut short keeps the rows it made
            Path(args.json).write_text(json.dumps(rows, indent=1, default=str), encoding="utf-8")
        print(f"{row['sweep_s']:5.1f}s {row['program'][:38]:<38} {_fill_text(row):>5} {_wall_text(row):>8} {','.join(row['faults']) or '-'}"
              + (f"  [{row['error'][:90]}]" if row.get("error") else ""), flush=True)
    if args.json:
        Path(args.json).write_text(json.dumps(rows, indent=1, default=str), encoding="utf-8")
    window.close()


def _fill_text(row):
    return "-" if row.get("fill") is None else f"{100 * row['fill']:.0f}%"


def _wall_text(row):
    wall = row.get("wall_s")
    if wall is None:
        return "-"
    return "inf" if wall == float("inf") else f"{wall:.1f} s"


def table(paths, out):
    rows = [row for path in paths for row in json.loads(Path(path).read_text(encoding="utf-8"))]
    order = {str(p.relative_to(ROOT)): i for i, (_, p) in enumerate(programs())}
    rows.sort(key=lambda row: order.get(row["path"], 10**6))
    fixes = {}
    notes = ROOT / "docs" / "lab" / "program_sweep_fixes.json"
    if notes.exists():
        fixes = json.loads(notes.read_text(encoding="utf-8"))
    good = sum(1 for row in rows if not row["faults"])
    lines = [
        "# The program sweep",
        "",
        "Made by `python tools/language/program_sweep.py` (offscreen). Each program is opened in the sandbox as File > Open "
        f"program opens it, played at the speed the window chose for {PLAY_S} s of wall time, then run to its stop. "
        f"Fill: the share of the view's width or height the bodies' path spans in the view the program opens in "
        f"(at least {LEAST_FILL:.0%} asked). Wall time: the run's simulated length over the pace Play kept "
        "(2 to 40 s asked). The pictures at the stop are in ~/Desktop/renderings/program_sweep/.",
        "",
        f"Programs with no fault: {good} of {len(rows)}.",
        "",
        "| program | group | works | fills view | in view | speed | wall time | faults | fixed what |",
        "|---|---|---|---|---|---|---|---|---|",
    ]
    for row in rows:
        works = "no" if row.get("error") else "yes"
        speed = row.get("speed_text", "-")
        lines.append(
            f"| {row['program']} | {row['group']} | {works} | {_fill_text(row)} | "
            f"{'-' if row.get('in_view') is None else ('yes' if row['in_view'] else 'no')} | {speed} | "
            f"{_wall_text(row)} | {', '.join(row['faults']) or 'none'}"
            + (f" ({row['error'][:120].replace('|', '/')})" if row.get("error") else "")
            + f" | {fixes.get(row['program'], '')} |"
        )
    kinds = {}
    for row in rows:
        for word in row["faults"]:
            kinds.setdefault(word, []).append(row["program"])
    lines += ["", "## Faults by kind", ""]
    lines += [f"- {word} ({len(keys)}): {', '.join(keys)}" for word, keys in sorted(kinds.items())] or ["- none"]
    Path(out).write_text("\n".join(lines) + "\n", encoding="utf-8")
    print(f"wrote {out}: {len(rows)} rows, {good} with no fault")


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    sub = parser.add_subparsers(dest="command", required=True)
    sub.add_parser("list")
    go = sub.add_parser("run")
    go.add_argument("--part")
    go.add_argument("--only")
    go.add_argument("--json")
    go.add_argument("--shots")
    join = sub.add_parser("table")
    join.add_argument("files", nargs="+")
    join.add_argument("--out", default=str(DEFAULT_OUT))
    args = parser.parse_args(argv)
    if args.command == "list":
        for i, (group, path) in enumerate(programs(), 1):
            print(i, group, path.stem)
    elif args.command == "run":
        run(args)
    else:
        table(args.files, args.out)


if __name__ == "__main__":
    main()
