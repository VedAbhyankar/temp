"""The sandbox's frame time for every preset: where a frame's time goes, step against drawing.

    python tools/bench/frame_profile.py                      all presets, 8 processes at a time
    python tools/bench/frame_profile.py --only 'TIER11*'     presets whose key matches a glob
    python tools/bench/frame_profile.py --speed 1            frames of the sandbox's own default speed

Each preset runs in its own process with a time limit (--limit, 90 s): the offscreen SandboxWindow
is sized as the sandbox opens (1600 x 980), the preset is loaded, and N frames (--frames, 30) are
played by the window's own `_tick` (viz.clock): the steps the speed asks for in a nominal 16 ms
frame, S * 0.016 / dt with the debt carried, within clock.FRAME_BUDGET of stepping (at speed None,
as many steps as that budget allows), then `refresh`. The harness calls `_tick` itself and times
its refresh by wrapping the window's `refresh`. Per frame: the time in `scene.step` (summed over
the frame's steps), the time in `refresh`, and the frame's total, by `time.perf_counter`. A scene
that reaches its stop is reset and played on (the row's last column is 1). Then the 25 slowest presets are
run again under cProfile for 10 frames, and the 15 functions of most cumulative time (and most
own time) are written to profiles/KEY.txt.

Output in logs/frame_profile_<stamp>/: frames.tsv, summary.md, profiles/, raw/ (one file per
preset), and DONE when finished. Nothing in engine/, simulation/ or viz/ is changed.
"""

import argparse
import cProfile
import fnmatch
import os
import pstats
import resource
import statistics
import subprocess
import sys
import time
from concurrent.futures import ThreadPoolExecutor
from datetime import datetime
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
SELF = Path(__file__).resolve()
NOMINAL_FRAME = 0.016  # s: the play timer's interval (viz.clock.FRAME_MS)
HEAD = ("key", "tier", "frame", "steps", "step_ms", "refresh_ms", "total_ms", "reset")


# ---------------------------------------------------------------- the worker, one preset


def _worker(key, frames, speed, raw, profile_out, budget):
    os.environ.setdefault("QT_QPA_PLATFORM", "offscreen")
    sys.path.insert(0, str(ROOT))
    from PySide6 import QtWidgets

    app = QtWidgets.QApplication.instance() or QtWidgets.QApplication([])
    from simulation import presets
    from simulation.observables import readings
    from viz import clock
    from viz.app import SandboxWindow

    preset = presets.find_preset(key)
    window = SandboxWindow()
    window.resize(1600, 980)  # as the sandbox opens (viz/__main__.py)
    window.show()
    started = time.perf_counter()
    window.load_preset(key)
    app.processEvents()
    load_s = time.perf_counter() - started

    scene = window.scene
    spent, depth = [0.0], [0]
    real_step = type(scene).step

    def timed_step(self, *a, **k):  # on the class: a look-ahead copy of the scene steps itself inside
        if self is not scene or depth[0]:  # a step of this scene is timed once, nested calls not
            return real_step(self, *a, **k)
        depth[0] = 1
        t = time.perf_counter()
        try:
            return real_step(self, *a, **k)
        finally:
            spent[0] += time.perf_counter() - t
            depth[0] = 0

    type(scene).step = timed_step
    dt = readings.figure(scene.step_size)["value"]
    window.speed, window._debt = speed, 0.0
    window._played_from = (time.monotonic(), 0.0)
    window._timer.start()  # the frames are played: the slow panels are read as in play (5 a second)
    refreshed = [0.0]
    refresh_real = window.refresh

    def timed_refresh():  # the window's _tick calls self.refresh(): this instance attribute answers
        t = time.perf_counter()
        refresh_real()
        refreshed[0] += time.perf_counter() - t

    window.refresh = timed_refresh

    def tick_once():
        """One `_tick` as the window plays it, the frame's elapsed time the nominal 16 ms."""
        window._last_tick = time.monotonic() - NOMINAL_FRAME
        window.steps_taken = 0
        window._tick()
        return window.steps_taken

    prof = cProfile.Profile() if profile_out else None
    out = open(raw, "w") if raw else None
    began = time.perf_counter()
    first_steps = 0
    for frame in range(frames):
        spent[0], refreshed[0] = 0.0, 0.0
        t0 = time.perf_counter()
        if prof:
            prof.enable()
        steps = tick_once()
        first_steps = first_steps or steps
        t2 = time.perf_counter()
        t1 = t2 - refreshed[0]
        if prof:
            prof.disable()
        did_reset = 0
        if scene.stopped or window.last_error_at_step:  # play on from the start, off the clock
            scene.reset()
            window.last_error_at_step = False
            did_reset = 1
        if out:
            row = (key, preset.tier, frame, steps, spent[0] * 1e3, (t2 - t1) * 1e3, (t2 - t0) * 1e3, did_reset)
            out.write("\t".join(f"{v:.4f}" if isinstance(v, float) else str(v) for v in row) + "\n")
            out.flush()
        if time.perf_counter() - began > budget:
            break
    if out:  # the cost of one step alone and of one refresh alone, from the state the frames left
        singles, calm = [], time.perf_counter()
        scene.reset()
        for _ in range(100):
            t = time.perf_counter()
            real_step(scene)
            singles.append(time.perf_counter() - t)
            if time.perf_counter() - calm > 12:
                break
        refreshes = []
        for _ in range(10):
            t = time.perf_counter()
            window.refresh()
            refreshes.append(time.perf_counter() - t)
        peak = resource.getrusage(resource.RUSAGE_SELF).ru_maxrss / 1e6  # bytes on macOS
        out.write(f"#load_s\t{load_s:.3f}\n#peak_mb\t{peak:.1f}\n#sim_dt\t{dt!r}\n")
        out.write(f"#step_med_ms\t{statistics.median(singles) * 1e3:.5f}\n#step_mean_ms\t{statistics.mean(singles) * 1e3:.5f}\n")
        out.write(f"#refresh_med_ms\t{statistics.median(refreshes) * 1e3:.4f}\n#first_steps\t{first_steps}\n")
        out.close()
    if prof:
        with open(profile_out, "w") as handle:
            for sort, title in (("cumulative", "cumulative time"), ("tottime", "own time")):
                stats = pstats.Stats(prof).sort_stats(sort)
                handle.write(f"# {key}: 15 functions of most {title}, {frames} frames, {steps} steps each\n")
                handle.write("# file:line(name)\tcalls\tseconds\n")
                for func in stats.fcn_list[:15]:
                    cc, nc, tt, ct, _ = stats.stats[func]
                    file, line, name = func
                    file = os.path.relpath(file, ROOT) if file.startswith(str(ROOT)) else file
                    handle.write(f"{file}:{line}({name})\t{nc}\t{(ct if sort == 'cumulative' else tt):.4f}\n")
                handle.write("\n")
    window.close()


# ---------------------------------------------------------------- the driver


def _run(key, args, frames, raw, profile_out=None):
    cmd = [sys.executable, str(SELF), "--worker", key, "--frames", str(frames), "--speed", args.speed, "--budget", str(args.budget)]
    if raw:
        cmd += ["--raw", str(raw)]
    if profile_out:
        cmd += ["--profile-out", str(profile_out)]
    env = dict(os.environ, QT_QPA_PLATFORM="offscreen")
    try:
        done = subprocess.run(cmd, env=env, capture_output=True, text=True, timeout=args.limit, cwd=ROOT)
        if done.returncode == 0:
            return "ok"
        return "error: " + (done.stderr.strip().splitlines() or ["?"])[-1][:150]
    except subprocess.TimeoutExpired:
        return "timeout"


def _read_raw(path):
    rows, meta = [], {}
    if not path.exists():
        return rows, meta
    for line in path.read_text().splitlines():
        if line.startswith("#"):
            k, _, v = line[1:].partition("\t")
            meta[k] = v
        else:
            rows.append(line.split("\t"))
    return rows, meta


def _pct(values, q):
    values = sorted(values)
    return values[min(len(values) - 1, int(q * len(values)))]


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--only", help="a glob on preset keys")
    ap.add_argument("--frames", type=int, default=30)
    ap.add_argument("--limit", type=float, default=90.0, help="seconds per preset process")
    ap.add_argument("--speed", default="1", help="simulated s per s (the sandbox's own is 1); 'none' for as many steps as the frame budget allows")
    ap.add_argument("--budget", type=float, default=30.0, help="seconds of frames in a process, then it stops")
    ap.add_argument("--jobs", type=int, default=8)
    ap.add_argument("--slowest", type=int, default=25, help="how many presets to profile")
    ap.add_argument("--profile-frames", type=int, default=10)
    ap.add_argument("--out", help="output folder (default logs/frame_profile_<stamp>)")
    ap.add_argument("--keys", help="preset keys, comma separated or @file, run again into --out")
    ap.add_argument("--summarize-only", action="store_true", help="read --out's raw/ again, run nothing")
    ap.add_argument("--worker", help=argparse.SUPPRESS)
    ap.add_argument("--raw", help=argparse.SUPPRESS)
    ap.add_argument("--profile-out", help=argparse.SUPPRESS)
    args = ap.parse_args()
    speed = None if args.speed == "none" else float(args.speed)
    if args.worker:
        _worker(args.worker, args.frames, speed, args.raw, args.profile_out, args.budget)
        return 0

    sys.path.insert(0, str(ROOT))
    from simulation import presets

    chosen = [p for p in presets.ALL if not args.only or fnmatch.fnmatch(p.key, args.only)]
    if args.keys:
        wanted = Path(args.keys[1:]).read_text().split() if args.keys.startswith("@") else args.keys.split(",")
        redo = [p for p in chosen if p.key in wanted]
    else:
        redo = chosen
    stamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    out = Path(args.out) if args.out else ROOT / "logs" / f"frame_profile_{stamp}"
    (out / "raw").mkdir(parents=True, exist_ok=True)
    (out / "profiles").mkdir(exist_ok=True)
    print(f"{len(chosen)} presets, {args.jobs} at a time, into {out}", flush=True)

    status = {}

    def one(preset):
        status[preset.key] = _run(preset.key, args, args.frames, out / "raw" / f"{preset.key}.tsv")
        print(f"{len(status)}/{len(chosen)} {preset.key} {status[preset.key]}", flush=True)

    with ThreadPoolExecutor(args.jobs) as pool:
        if not args.summarize_only:
            list(pool.map(one, redo))

    table = {}
    with open(out / "frames.tsv", "w") as handle:
        handle.write("\t".join(HEAD) + "\n")
        for preset in chosen:
            rows, meta = _read_raw(out / "raw" / f"{preset.key}.tsv")
            if preset.key not in status:  # not run now: the earlier run's, ok if it finished
                status[preset.key] = "ok" if "first_steps" in meta else "timeout or error (earlier run)"
            for row in rows:
                handle.write("\t".join(row) + "\n")
            if not rows:
                table[preset.key] = dict(tier=str(preset.tier), status=status[preset.key], n=0)
                continue
            col = lambda i: [float(r[i]) for r in rows]  # noqa: E731
            step, refresh, total = col(4), col(5), col(6)
            t = dict(
                tier=str(preset.tier), status=status[preset.key], n=len(rows), steps=int(rows[0][3]),
                step_med=statistics.median(step), step_p90=_pct(step, 0.9),
                ref_med=statistics.median(refresh), ref_p90=_pct(refresh, 0.9),
                tot_med=statistics.median(total), tot_p90=_pct(total, 0.9),
                resets=sum(int(r[7]) for r in rows), step_sum=sum(step), ref_sum=sum(refresh), tot_sum=sum(total),
                load=float(meta.get("load_s", "nan")), peak=float(meta.get("peak_mb", "nan")),
                sim_dt=float(meta["sim_dt"]) if "sim_dt" in meta else float("nan"),
                one_step=float(meta.get("step_med_ms", "nan")), one_refresh=float(meta.get("refresh_med_ms", "nan")),
            )  # fmt: skip
            # sim s per wall s the stepping alone allows, and the speed at which step and refresh just fill 16.7 ms
            t["rt_factor"] = t["sim_dt"] / (t["one_step"] / 1e3) if t["one_step"] > 0 else float("nan")
            t["max_speed"] = max(0.0, 16.7 - t["one_refresh"]) / t["one_step"] * t["sim_dt"] / 0.0167 if t["one_step"] > 0 else float("nan")
            t["sim_per_wall"] = t["steps"] * t["sim_dt"] * t["n"] / (t["tot_sum"] / 1e3) if t["tot_sum"] else float("nan")
            table[preset.key] = t

    ranked = sorted((k for k, t in table.items() if t["n"]), key=lambda k: -table[k]["tot_med"])
    def profiled(key):
        _run(key, args, args.profile_frames, None, out / "profiles" / f"{key}.txt")
        print(f"profiled {key}", flush=True)

    if not args.summarize_only:
        with ThreadPoolExecutor(args.jobs) as pool:
            list(pool.map(profiled, ranked[: args.slowest]))
    _summary(out, args, chosen, table, ranked)
    (out / "DONE").write_text(datetime.now().isoformat() + "\n")
    print("DONE", flush=True)
    return 0


def _tier_order(tier):
    digits = "".join(c for c in tier if c.isdigit())
    return (int(digits) if digits else 99, tier)


def _summary(out, args, chosen, table, ranked):
    L = [f"# Frame profile, {datetime.now():%Y-%m-%d %H:%M}", "",
         f"{len(chosen)} presets, {args.frames} frames each, speed {args.speed}; a frame is clock.FRAME_BUDGET of stepping "
         f"steps (speed none) or the steps of {NOMINAL_FRAME * 1e3:g} ms, then refresh.", ""]  # fmt: skip
    bad = {k: t["status"] for k, t in table.items() if t["status"] != "ok"}
    L += [f"Presets that timed out or failed: {len(bad)}.", ""]
    for k, s in sorted(bad.items()):
        L.append(f"- {k}: {s} ({table[k]['n']} frames)")
    live = [t for t in table.values() if t["n"]]
    if live:
        L += ["", f"Median of the presets' median frame time: {statistics.median(t['tot_med'] for t in live):.1f} ms; "
              f"presets within 16.7 ms: {sum(t['tot_med'] <= 16.7 for t in live)} of {len(live)}.", ""]  # fmt: skip
        s, r, a = (sum(t[k] for t in live) for k in ("step_sum", "ref_sum", "tot_sum"))
        L += [f"Share of all the time: stepping {100 * s / a:.1f} %, refresh (drawing and readings) "
              f"{100 * r / a:.1f} %, other {100 * (a - s - r) / a:.1f} %.", ""]  # fmt: skip
    L += ["## Median frame time by tier", "",
          "| tier | presets | median of medians (ms) | slowest median (ms) | step share | refresh share |",
          "|---|---|---|---|---|---|"]  # fmt: skip
    tiers = {}
    for t in table.values():
        if t["n"]:
            tiers.setdefault(t["tier"], []).append(t)
    for tier in sorted(tiers, key=_tier_order):
        ts = tiers[tier]
        a = sum(t["tot_sum"] for t in ts)
        L.append(f"| {tier} | {len(ts)} | {statistics.median(t['tot_med'] for t in ts):.1f} | "
                 f"{max(t['tot_med'] for t in ts):.1f} | {100 * sum(t['step_sum'] for t in ts) / a:.0f} % | "
                 f"{100 * sum(t['ref_sum'] for t in ts) / a:.0f} % |")  # fmt: skip
    L += ["", "## The 40 slowest", "",
          "| preset | tier | steps/frame | step med (ms) | step p90 | refresh med | refresh p90 | total med | total p90 | one step (ms) | dt (s) | stepping alone: x real time | top speed at 60 fps | peak MB |",
          "|---|---|---|---|---|---|---|---|---|---|---|---|---|---|"]  # fmt: skip
    for k in ranked[:40]:
        t = table[k]
        L.append(f"| {k} | {t['tier']} | {t['steps']} | {t['step_med']:.1f} | {t['step_p90']:.1f} | {t['ref_med']:.1f} | "
                 f"{t['ref_p90']:.1f} | {t['tot_med']:.1f} | {t['tot_p90']:.1f} | {t['one_step']:.3f} | {t['sim_dt']:.3g} | {t['rt_factor']:.3g} | {t['max_speed']:.3g} | {t['peak']:.0f} |")  # fmt: skip
    sums, counts = {}, {}
    for path in sorted((out / "profiles").glob("*.txt")):
        for line in path.read_text().split("\n\n")[0].splitlines():
            if line.startswith("#"):
                continue
            name, calls, secs = line.split("\t")
            if name.startswith("tools/bench/frame_profile.py"):
                continue
            sums[name] = sums.get(name, 0.0) + float(secs)
            counts[name] = counts.get(name, 0) + 1
    L += ["", "## Functions recurring in the profiles (cumulative seconds summed across presets)", "",
          "| function | presets | summed s |", "|---|---|---|"]  # fmt: skip
    for name in sorted(sums, key=lambda n: -sums[n])[:30]:
        L.append(f"| {name} | {counts[name]} | {sums[name]:.2f} |")
    (out / "summary.md").write_text("\n".join(L) + "\n")


if __name__ == "__main__":
    sys.exit(main())
