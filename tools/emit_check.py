"""Check the emit stage's back ends against the reference engine (docs/project/plans/action_language.md, section 9).

    python tools/emit_check.py [--backends emitted-py,emitted-c] [--skip-reference-time] FILE...

For each world: the reference engine's state after every step must lie inside each back end's enclosure, and each watch
must fire inside the back end's window, or the back end's window lie inside the reference's (which adds the declared
error of its integrator). Prints the wall time of each back end (the C build is made before the clock
starts), the speed-up over the reference, and the enclosures' widths at the stop. With --skip-reference-time the
reference's time is that of its run with the watches, which includes the stages before the run. Runs under CPython
and pypy3.
"""

from __future__ import annotations

import argparse
import platform
import sys
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
sys.path.insert(0, str(ROOT / "tools"))

from simulation.language import emit, emit_targets, pipeline  # noqa: E402
from simulation.language import run as R  # noqa: E402


def reference_states(form, steps, emitted):
    """The reference engine's state after each of `steps` scene steps, in the emitted state's order (floats)."""
    made = R.make_calls(form)
    scene = made.scene
    out = []
    if emitted.method == "boris":
        names = [n.split(".")[0] for n in emitted.observables[::2]]
        for _ in range(steps):
            scene.step()
            places, halves = scene._charges.main
            by_name = {scene.get_object(k).name: k for k in places}
            row = []
            for table in (places, halves):
                for name in names:
                    row += [float(c.value) for c in table[by_name[name]].components]
            out.append(row)
        return out
    if emitted.method == "scene":
        by_name = {o.name: o for o in scene._objects.values()}
        for _ in range(steps):
            scene.step()
            row = []
            for key in ("x", "v"):
                for name in emitted.scene_bodies:
                    value = getattr(by_name[name].particle, key)
                    row += [float(c.value) for c in value.components] if hasattr(value, "components") \
                        else [float(value.value)]
            out.append(row)
        return out
    record = next(iter(scene.lagrangian_systems().values()))
    for _ in range(steps):
        scene.step()
        out.append([float(x) for x in record.phase.q] + [float(x) for x in record.phase.p])
    return out


def reference_watches(text, path):
    """Each watch's (low, high) from the reference run's table, and its wall time."""
    from scene_tools import run as run_command
    start = time.perf_counter()
    outcome = run_command.execute(text, file=str(path), folder=path.parent)
    wall = time.perf_counter() - start
    found = {}
    if outcome.result is not None:
        from simulation.language import answers as A
        for watch in outcome.form.watches:
            answer = A.answer(outcome.result, A.window(watch.label, 1))
            if answer.error is None:
                found[watch.label] = (float(answer.value.lower), float(answer.value.upper))
    return found, wall


def check(path, backends, time_reference=True):
    text = path.read_text(encoding="utf-8")
    checked = pipeline.check(text, file=str(path), folder=path.parent)
    start = time.perf_counter()
    emitted = emit.emit_form(checked.form, path.stem)
    emit_wall = time.perf_counter() - start
    watches, ref_wall = reference_watches(text, path)  # the run with its watches, when no second run is timed
    if time_reference:
        start = time.perf_counter()
        R.run(checked.form)
        ref_wall = time.perf_counter() - start
    rows, references = [], {}
    for backend in backends:
        if backend == "emitted-c":
            emit_targets.build_c(emitted)  # the build is cached, outside the clock
        start = time.perf_counter()
        run = emit_targets.run(emitted, backend)
        wall = time.perf_counter() - start
        steps = len(run.states) - 1
        if steps not in references:  # one reference run serves every back end
            references[steps] = reference_states(checked.form, steps, emitted)
        reference = references[steps]
        outside, worst = 0, 0.0
        for k in range(steps):
            state, seen = run.states[k + 1], run.seen[k + 1]
            pairs = [(state[2 * i], state[2 * i + 1], reference[k][i]) for i in emitted.compare]
            pairs += [(seen[2 * o], seen[2 * o + 1], reference[k][r]) for o, r in emitted.observed_compare]
            for lo, hi, v in pairs:
                if not lo <= v <= hi:
                    outside += 1
                    worst = max(worst, max(lo - v, v - hi))
        last = run.states[-1]
        widths = [(last[2 * i + 1] - last[2 * i]) for i in emitted.compare]
        scale = max(max(abs(row[i]) for row in reference for i in emitted.compare), 1e-300)
        relative = max(widths) / scale  # the widest enclosure over the largest value the state reaches
        fired = []
        for label, window in run.windows.items():
            ref = watches.get(label)
            # the reference's window inside the back end's; or the back end's inside the reference's, which adds its
            # integrator's declared error to its ranges (A0.16, A5.6) and so is the wider
            inside = window is not None and ref is not None and window[0] <= ref[0] and ref[1] <= window[1]
            within = window is not None and ref is not None and ref[0] <= window[0] and window[1] <= ref[1]
            fired.append(f"{label} {window} ref {ref} {'inside' if inside else 'within' if within else 'OUTSIDE'}")
        rows.append((backend, wall, steps, outside, worst, max(widths), relative, fired))
    return emitted, ref_wall, emit_wall, rows


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    parser.add_argument("files", nargs="+")
    parser.add_argument("--backends", default="emitted-py,emitted-c")
    parser.add_argument("--skip-reference-time", action="store_true")
    args = parser.parse_args(argv)
    print(f"interpreter {platform.python_implementation()} {platform.python_version()}")
    print("world  backend  wall_s  speedup  steps  outside  widest  widest_relative  watches")
    status = 0
    for file in args.files:
        timed = not args.skip_reference_time
        emitted, ref_wall, emit_wall, rows = check(Path(file), args.backends.split(","), timed)
        print(f"{Path(file).stem}  reference  {ref_wall:.3f}  1  -  -  -  -  (emit stage {emit_wall:.2f} s)")
        for backend, wall, steps, outside, worst, widest, rel, fired in rows:
            print(f"{Path(file).stem}  {backend}  {wall:.3f}  {ref_wall / wall:.1f}  {steps}  {outside}  "
                  f"{widest:.3g}  {rel:.3g}  {'; '.join(fired)}")
            status |= bool(outside)
    return status


if __name__ == "__main__":
    sys.exit(main())
