"""python3 -m viz.gpu3d.benchmark [--counts 1 10 100 1000] [--frames 40] [--json PATH]

The frame time of the GPU 3D view against the solid view, at N bodies. The stress scene is a
real snapshot of a preset (simulation.readings) whose bodies are copied N times and put on
inclined orbits about the origin, each with a path of PATH_POINTS places behind it; the data
of each frame is built before the clock starts, so the clock holds the view's own work.

For each N and each view, per frame: show_state (the feed), then the time until the frame is
drawn. The solid view's frame is repaint(), drawn synchronously. The GPU view's frame ends when
the Qt Quick window has finished rendering the frame (afterFrameEnd); the next frame is fed at
once, so a slow GPU shows as a longer frame. Qt Quick 3D draws only on a screen: under
QT_QPA_PLATFORM=offscreen it draws nothing, so this module measures the solid view only and
prints the platform it ran on. Needs the window on screen, about a minute.
"""

import argparse
import json
import math
import statistics
import sys
import time

PATH_POINTS = 50  # places in each body's path
WARMUP = 5  # frames drawn and not counted (--warmup)
SIZE = (900, 700)  # the view's size in points, for both views


def stress_frames(count, frames, warmup=None, grow=False):
    """(snapshot, paths) for each of `frames` frames of `count` bodies: a preset's snapshot as the
    template of every body, each moved on its own inclined circle. Each path is the last PATH_POINTS
    places (a window that slides, every place new each frame), or, with `grow`, every place since
    the start (as a recording grows: one new place a frame)."""
    from simulation import presets
    from simulation.observables import readings

    template = readings.snapshot(presets.load(presets.find_preset("ADAMS_PLANET")))
    body = template["objects"][1]
    shapes = []
    for i in range(count):
        radius = 1.0e11 * (1.0 + 0.02 * (i % 97))
        speed = 0.3 / (1.0 + 0.01 * (i % 53))
        phase = 2.0 * math.pi * ((i * 0.618033988749895) % 1.0)
        tilt = 0.9 * math.sin(i)
        shapes.append((radius, speed, phase, tilt))

    def place(i, t):
        radius, speed, phase, tilt = shapes[i]
        angle = phase + speed * t
        flat = radius * math.cos(angle), radius * math.sin(angle)
        return (flat[0], flat[1] * math.sin(tilt), flat[1] * math.cos(tilt))

    for frame in range((WARMUP if warmup is None else warmup) + frames):
        now = 0.05 * frame
        objects, paths = [], {}
        for i in range(count):
            here = place(i, now)
            found = {**body["x"], "components": [{"value": c, "radius": 0.0} for c in here]}
            objects.append({**body, "id": f"obj{i}", "name": f"body {i}", "x": found,
                            "color": f"#{(i * 2654435761) % 0xFFFFFF:06x}"})  # fmt: skip
            if grow:
                paths[f"obj{i}"] = [place(i, 0.05 * k) for k in range(frame + PATH_POINTS + 1)]
            else:
                paths[f"obj{i}"] = [place(i, now - 0.05 * k) for k in range(PATH_POINTS, -1, -1)]
        yield {**template, "objects": objects}, paths


def median_ms(samples):
    return 1000.0 * statistics.median(samples)


def measure_solid(app, count, frames, side_views, warmup):
    from viz.views.solid_view import SolidView

    view = SolidView()
    view.resize(*SIZE)
    view.set_side_views(side_views)
    view.show()
    feed, drawn = [], []
    for k, (snapshot, paths) in enumerate(stress_frames(count, frames, warmup)):
        app.processEvents()
        t0 = time.perf_counter()
        view.show_state(snapshot, [], paths, {}, {}, None)
        t1 = time.perf_counter()
        view.repaint()
        t2 = time.perf_counter()
        if k >= warmup:
            feed.append(t1 - t0)
            drawn.append(t2 - t0)
    view.close()
    return median_ms(feed), median_ms(drawn)


def measure_gpu(app, count, frames, warmup, grow=False):
    from PySide6.QtCore import QEventLoop, QTimer

    from viz.gpu3d.view import Gpu3DView

    view = Gpu3DView()
    view.resize(*SIZE)
    view.show()
    loop = QEventLoop()
    window = view.quickWindow()
    stamps = {}
    window.beforeSynchronizing.connect(lambda: stamps.setdefault("start", time.perf_counter()))
    window.afterFrameEnd.connect(loop.quit)
    feed, drawn, render = [], [], []
    fed = []
    for k, (snapshot, paths) in enumerate(stress_frames(count, frames, warmup, grow)):
        stamps.clear()
        t0 = time.perf_counter()
        view.show_state(snapshot, [], paths, {}, {}, None)
        t1 = time.perf_counter()
        QTimer.singleShot(2000, loop.quit)  # a frame that never comes ends the wait
        loop.exec()
        t2 = time.perf_counter()
        if k >= warmup:
            feed.append(t1 - t0)
            drawn.append(t2 - t0)
            fed.append(view.fed_places)
            if "start" in stamps:
                render.append(t2 - stamps["start"])
    spheres = view.sphere_count
    view.close()
    return median_ms(feed), median_ms(drawn), median_ms(render or [0.0]), spheres, statistics.median(fed)


def main(argv=None):
    parser = argparse.ArgumentParser(prog="python3 -m viz.gpu3d.benchmark")
    parser.add_argument("--counts", type=int, nargs="+", default=[1, 10, 100, 1000])
    parser.add_argument("--frames", type=int, default=40)
    parser.add_argument("--warmup", type=int, default=WARMUP)
    parser.add_argument("--only", choices=["solid", "solid-alone", "gpu"], help="measure one view only")
    parser.add_argument("--growing", action="store_true", help="paths grow by a place a frame, not slide")
    parser.add_argument("--json", help="write the table here")
    args = parser.parse_args(argv)

    from PySide6.QtGui import QGuiApplication
    from PySide6.QtWidgets import QApplication

    app = QApplication(sys.argv[:1])
    on_screen = QGuiApplication.platformName() != "offscreen"
    rows = []
    print(f"platform {QGuiApplication.platformName()}, view {SIZE[0]}x{SIZE[1]}, "
          f"{PATH_POINTS}-point paths, median of {args.frames} frames after {args.warmup} of warm-up")  # fmt: skip
    for count in args.counts:
        row = {"bodies": count}
        if args.only in (None, "solid"):
            row["solid_feed"], row["solid_frame"] = measure_solid(
                app, count, args.frames, True, args.warmup)  # fmt: skip
        if args.only in (None, "solid-alone"):
            row["solid_alone_feed"], row["solid_alone_frame"] = measure_solid(
                app, count, args.frames, False, args.warmup)  # fmt: skip
        if on_screen and args.only in (None, "gpu"):
            (row["gpu_feed"], row["gpu_frame"], row["gpu_render"], row["gpu_spheres"],
             row["gpu_places_written"]) = measure_gpu(app, count, args.frames, args.warmup, args.growing)  # fmt: skip
        rows.append(row)
        print({key: round(value, 2) if isinstance(value, float) else value
               for key, value in row.items()}, flush=True)  # fmt: skip
    if args.json:
        with open(args.json, "w", encoding="utf-8") as out:
            json.dump(rows, out, indent=1)
    return 0


if __name__ == "__main__":
    sys.exit(main())
