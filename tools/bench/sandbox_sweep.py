"""The sandbox sweep: what the owner meets on the presets of Tiers 0 and 1, found by a tool.

    python tools/bench/sandbox_sweep.py [--tier 0 1] [--keys A B ...] [--frames N] [--immediate] [--out FILE.md]

Offscreen (QT_QPA_PLATFORM=offscreen), each preset opens in viz's SandboxWindow, loaded as the app loads one
(its preview run in a thread of its own). The sweep then

  (a) presses Play the way the button does (the play button's click), drives the event loop for a fixed number
      of frames, and records whether the scene's time advanced and how far; and presses Step from a reset scene;
  (b) at each frame, records whether every body's drawn place lies inside the rectangle of the view shown (the
      line, the plane or the solid view), and how far outside it goes at worst;
  (c) records the cost of each frame (the event loop's turn that took the timer's tick: the stepping, the
      readings and every repaint) as the CPU time of the window's thread, so that other work on the machine does
      not inflate it, and the frames over the 16.7 ms budget.

When the preview run has arrived and the scene cannot be stepped at the speed asked, Play shows the recorded run
(viz.recorded_play); the table says which each preset played from, and the stepping the live scene owes at the end
(the pause pays it in slices).

It prints one row per preset and writes docs/lab/sandbox_sweep.md. Nothing is computed here but timings and
pixel positions read from the views; the window reads the Scene.

By default each preset's preview is waited for before Play (the settled state: what a person sees who waits);
--immediate presses Play at once (the state while the preview thread still runs).
"""

import argparse
import json
import os
import statistics
import sys
import threading
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT))
os.environ.setdefault("QT_QPA_PLATFORM", "offscreen")

BUDGET_MS = 1000.0 / 60.0  # the frame budget: 16.7 ms
FRAMES = 90  # about a second and a half of play
DEFAULT_OUT = ROOT / "docs" / "lab" / "sandbox_sweep.md"
SIZE = (1440, 860)  # the window, a laptop screen
GRACE_PX = 1.0  # a place this near the edge counts as inside


def preset_keys(tiers=("0", "1")):
    """The keys of every preset of these tiers, in the order the sandbox lists them."""
    from simulation import presets

    return [p.key for p in presets.ALL if str(p.tier) in tiers]


def wait_for_preview(app, window, limit=120.0):
    """Let the preview run of the preset just loaded finish and arrive in the window."""
    end = time.perf_counter() + limit
    while time.perf_counter() < end:
        app.processEvents()
        if not window.preview_pending and not any(t.name == "preview" and t.is_alive() for t in threading.enumerate()):
            break
        time.sleep(0.01)
    app.processEvents()


def places_outside(window):
    """(count of bodies outside, the worst distance outside in pixels, bodies) of the view shown."""
    view = window.scene_view()
    bodies = getattr(view, "_bodies", [])
    outside, worst = 0, 0.0
    if hasattr(view, "_screen_points"):  # the plane and the solid view
        width, height = view._drawn_width(), view.height()
        for point in view._screen_points().values():
            over = max(-point.x(), point.x() - width, -point.y(), point.y() - height, 0.0)
            if over > GRACE_PX:
                outside, worst = outside + 1, max(worst, over)
    elif hasattr(view, "to_screen"):  # the line
        length = view.height() if view.vertical else view.width()
        for body in bodies:
            along = view.to_screen(body["x"]["value"])
            over = max(-along, along - length, 0.0)
            if over > GRACE_PX:
                outside, worst = outside + 1, max(worst, over)
    return outside, worst, len(bodies)


def zoom_in(window):
    """Zoom the view shown to a third of its fit about the first body, as a person's wheel does."""
    view = window.scene_view()
    if hasattr(view, "_range"):  # the line: the middle third of the range
        low, high = view.visible_range()
        mid = 0.5 * (low + high)
        view._range = (mid - (high - low) / 6, mid + (high - low) / 6)
    elif hasattr(view, "_screen_points") and view._screen_points():
        point = next(iter(view._screen_points().values()))
        zoomed = view.projection().zoomed(3.0, point.x(), point.y())
        view._view = (zoomed.centre, zoomed.scale) if hasattr(zoomed, "centre") else zoomed
    view.update()


def sweep_one(app, window, key, frames, immediate, zoomed=False):
    """The three measurements for one preset: a dict."""
    from simulation.observables import readings

    row = {"key": key}
    window.load_preset(key)
    preset = window.preset
    row["tier"] = str(preset.tier)
    row["axes"] = window.scene.axes
    row["view"] = type(window.scene_view()).__name__.replace("View", "").lower()
    row["step_size"] = readings.figure(window.scene.step_size)["value"]
    row["stop"] = None if window.scene.stop is None else readings.stop_label(window.scene)
    if not immediate:
        wait_for_preview(app, window)
    app.processEvents()
    t0 = readings.figure(window.scene.time)["value"]
    if zoomed:
        zoom_in(window)
        app.processEvents()
    row["outside_at_start"] = places_outside(window)[0] > 0

    # (a), (b), (c): play, as the button does
    ticks = []
    window._timer.timeout.connect(lambda: ticks.append(time.perf_counter()))
    window.time_bar.play_button.click()
    row["playing_after_click"] = window.playing
    frame_ms, out_frames, worst, seen = [], 0, 0.0, 0
    started = time.perf_counter()
    end = started + frames * 0.0167
    while time.perf_counter() < end:
        began = time.thread_time()  # the window thread's own CPU time: a machine busy with other work does not inflate it
        app.processEvents()
        if len(ticks) > seen:  # the turn that took a tick: stepping, readings and repaints
            seen = len(ticks)
            frame_ms.append((time.thread_time() - began) * 1000.0)
            count, over, _ = places_outside(window)
            if count:
                out_frames += 1
                worst = max(worst, over)
        else:
            time.sleep(0.001)
    was_playing = window.playing
    recorded = window._playhead is not None  # Play handed over to the recorded run (viz.recorded_play)
    t1 = window.shown_time()  # the playhead while it is ahead of the live scene
    row["recorded"] = recorded
    row["catch_up_s"] = window._steps_owed() * window._step_cost if recorded else 0.0  # the live scene's debt, as stepping
    ended = recorded and window._playhead >= window.preview_record.end
    window.pause()
    row["play_advanced"] = abs(t1 - t0)  # a run backward advances by its negative step
    row["stopped"] = bool(window.scene.stopped) or bool(ended)
    row["pace"] = row["play_advanced"] / (time.perf_counter() - started)  # sim-s per second of play, 1 asked
    row["still_playing_at_end"] = was_playing
    row["ticks"] = len(frame_ms)
    row["frames_out"] = out_frames
    row["worst_out_px"] = worst
    row["over_budget"] = sum(1 for ms in frame_ms if ms > BUDGET_MS)
    row["median_ms"] = statistics.median(frame_ms) if frame_ms else 0.0
    row["p95_ms"] = sorted(frame_ms)[int(0.95 * (len(frame_ms) - 1))] if frame_ms else 0.0
    row["max_ms"] = max(frame_ms, default=0.0)
    row["frame_ms"] = [round(ms, 1) for ms in frame_ms]  # each frame, in order: where a stall falls (the JSON only)
    # a stall is a frame the eye catches: over 33 ms and twice the median (a scene that costs 25 ms a frame
    # throughout plays evenly at 40 frames a second; one frame of 60 ms among 10 ms ones is a hitch)
    row["stalls"] = sum(1 for ms in frame_ms if ms > 33.0 and ms > 2.0 * row["median_ms"])
    row["error"] = window.last_error or ""
    window._timer.timeout.disconnect()  # the sweep's probe; the window's own tick reconnected below
    window._timer.timeout.connect(window._tick)

    # step from a reset scene
    window.reset()
    s0 = readings.figure(window.scene.time)["value"]
    window.step_once()
    row["step_advanced"] = abs(readings.figure(window.scene.time)["value"] - s0)
    return row


def faults(row, frames):
    """The faults of a row, as short words; none if it plays, stays in view and keeps its frames in budget."""
    found = []
    if row["play_advanced"] <= 0.0 and row["step_advanced"] > 0.0:
        found.append("play-dead")
    elif row["play_advanced"] <= 0.0:
        found.append("no-advance")
    if row["outside_at_start"]:
        found.append("off-at-start")
    if row["frames_out"]:
        found.append("off-screen")
    if row["ticks"] < 0.5 * frames and not row["stopped"]:  # the timer asks for 60 ticks a second
        found.append("few-ticks")
    if row["stalls"] > 0.05 * max(row["ticks"], 1):
        found.append("hitches")
    if row["median_ms"] > BUDGET_MS:
        found.append("under-60fps")
    if row["pace"] < 0.7 and not row["stopped"] and row["step_size"] * 4 <= 1.0:
        found.append("lags")  # the engine's step costs more than the speed asked leaves it, and no recording stood in
    if row["error"]:
        found.append("error")
    return found


def _source(row):
    """Where play drew from: the live scene, or the recorded run (and the live scene's debt at the end, s of stepping)."""
    if not row.get("recorded"):
        return "live"
    return f"recording (live owes {row.get('catch_up_s', 0.0):.1f} s)"


def table(rows, frames, immediate):
    lines = [
        "# The sandbox sweep, Tiers 0 and 1",
        "",
        "Made by `python tools/bench/sandbox_sweep.py` (offscreen). Each preset is loaded as the app loads it, "
        f"{'played at once' if immediate else 'played once its preview has arrived'}, and driven for about "
        f"{frames} frames ({frames * 16.7 / 1000:.1f} s). Budget per frame: {BUDGET_MS:.1f} ms.",
        "",
        "Columns: view; dt (the scene's step); sim-s that play advanced / that one step advanced; where play drew from "
        "(the live scene, or the preview run recorded by the engine, with the stepping the live scene owes at the end, "
        "which a pause pays in slices); frames "
        "with a body outside the view (and the worst distance outside, px); frames over budget of the ticks "
        "taken; median, 95th percentile and worst frame (ms; the CPU time of the window's thread, so that other work on the "
        "machine does not inflate it); faults.",
        "",
        "| preset | view | dt (s) | play (s) | step (s) | pace (x) | shown from | out of view | over budget | median / p95 / max (ms) | faults |",
        "|---|---|---|---|---|---|---|---|---|---|---|",
    ]
    for row in rows:
        lines.append(
            f"| {row['key']} | {row['view']} | {row['step_size']:g} | {row['play_advanced']:.4g} | "
            f"{row['step_advanced']:.3g} | {row['pace']:.2f} | {_source(row)} | {row['frames_out']}/{row['ticks']} ({row['worst_out_px']:.0f} px) | "
            f"{row['over_budget']}/{row['ticks']} ({row['stalls']} stalls) | {row['median_ms']:.1f} / {row['p95_ms']:.1f} / "
            f"{row['max_ms']:.1f} | {', '.join(row['faults']) or 'none'} |"
        )
    kinds = {}
    for row in rows:
        for word in row["faults"]:
            kinds.setdefault(word, []).append(row["key"])
    lines += ["", "## What the faults left are", ""]
    if kinds:
        lines += [f"- {word}: {', '.join(keys)}" for word, keys in sorted(kinds.items())]
    else:
        lines += ["- none: every preset played, stayed in view and kept its frames in budget."]
    lines += ["- a scene of prescribed paths plays from a recording when the engine cannot keep pace: the "
              "recording holds the simulation's reading of each path and of the handedness at up to 240 moments "
              "of the run (`readings.prescribed_samples`), and a frame shows the sample at or before the playhead. "
              "A scene with no body (the handedness sweeps, the wheel) has nothing to record and plays live, which "
              "the cheaper readings now keep in budget.",
              "- a run of under half a second has few ticks: the frame after Play's click (the panels' first update, "
              "35 ms for ten bodies) and the frame that closes the run (the live scene's reading) each weigh more than "
              "the 5% of ticks the rule allows for stalls.",
              "- the sweep is one machine's reading: a frame is its thread's CPU time, but a machine under other "
              "work still inflates a frame through its caches."]
    lines += ["", "## Where play drew from", "",
              f"- the live scene: {sum(1 for r in rows if not r.get('recorded'))}",
              f"- the recorded run: {sum(1 for r in rows if r.get('recorded'))}"]
    lines += ["", "## Faults by kind", ""]
    for word, keys in sorted(kinds.items()):
        lines.append(f"- {word}: {len(keys)}")
    lines.append(f"- presets with no fault: {sum(1 for r in rows if not r['faults'])} of {len(rows)}")
    return "\n".join(lines) + "\n"


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    parser.add_argument("--tier", nargs="*", default=["0", "1"])
    parser.add_argument("--keys", nargs="*")
    parser.add_argument("--frames", type=int, default=FRAMES)
    parser.add_argument("--immediate", action="store_true", help="press Play before the preview arrives")
    parser.add_argument("--out", default=str(DEFAULT_OUT), help="the markdown table to write ('' for none)")
    parser.add_argument("--zoomed", action="store_true", help="zoom the view in by hand before Play: the follow is measured")
    parser.add_argument("--part", help="I/N: only the presets whose place in the list is I, I+N, ... (a long sweep in runs of under three minutes)")
    parser.add_argument("--json", help="also write the rows here (a part's rows, to be joined by --table)")
    parser.add_argument("--table", nargs="*", help="no run: join these JSON files of rows into the --out table")
    args = parser.parse_args(argv)
    if args.table:
        rows = [row for path in args.table for row in json.loads(Path(path).read_text(encoding="utf-8"))]
        order = {key: i for i, key in enumerate(preset_keys(tuple(args.tier)))}
        rows.sort(key=lambda row: order.get(row["key"], 0))
        Path(args.out).write_text(table(rows, args.frames, args.immediate), encoding="utf-8")
        print(f"wrote {args.out}: {len(rows)} rows")
        return rows

    from PySide6 import QtWidgets

    app = QtWidgets.QApplication.instance() or QtWidgets.QApplication([sys.argv[0]])
    from viz.app import SandboxWindow
    from viz.chrome.paper import use_paper

    use_paper(app)
    SandboxWindow.previews_in_background()  # as the app does
    window = SandboxWindow()
    window.resize(*SIZE)
    window.show()
    rows = []
    keys = args.keys or preset_keys(tuple(args.tier))
    if args.part:
        index, parts = (int(n) for n in args.part.split("/"))
        if not 1 <= index <= parts:
            parser.error("--part I/N counts I from 1 to N")
        keys = keys[index - 1::parts]  # 1/N starts at the first preset: N parts cover every one
    for key in keys:
        try:
            row = sweep_one(app, window, key, args.frames, args.immediate, args.zoomed)
            row["faults"] = faults(row, args.frames)
        except Exception as failure:  # noqa: BLE001 - a preset the sweep cannot open is a row of its own
            row = {"key": key, "view": "?", "step_size": 0.0, "play_advanced": 0.0, "step_advanced": 0.0,
                   "frames_out": 0, "ticks": 0, "stalls": 0, "stopped": False, "pace": 0.0, "worst_out_px": 0.0, "over_budget": 0, "median_ms": 0.0,
                   "p95_ms": 0.0, "max_ms": 0.0, "faults": [f"exception {type(failure).__name__}: {failure}"]}  # fmt: skip
        rows.append(row)
        print(
            f"{row['key']:<40} {row['view']:<6} dt={row['step_size']:<8g} play={row['play_advanced']:<9.4g} "
            f"step={row['step_advanced']:<9.3g} out={row['frames_out']}/{row['ticks']} "
            f"({row['worst_out_px']:.0f}px) slow={row['over_budget']}/{row['ticks']} stalls={row['stalls']} "
            f"max={row['max_ms']:.0f}ms  {','.join(row['faults']) or '-'}",
            flush=True,
        )
    if args.json:
        Path(args.json).write_text(json.dumps(rows, indent=1, default=list), encoding="utf-8")
    if args.out:
        Path(args.out).parent.mkdir(parents=True, exist_ok=True)
        Path(args.out).write_text(table(rows, args.frames, args.immediate), encoding="utf-8")
        print(f"wrote {args.out}")
    window.close()
    return rows


if __name__ == "__main__":
    main()
