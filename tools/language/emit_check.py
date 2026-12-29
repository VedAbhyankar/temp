"""Check the emit stage's back ends against the reference engine (docs/project/plans/action_language.md, section 9).

    python tools/language/emit_check.py [--backends emitted-py,emitted-c] [--skip-reference-time] FILE...
    python tools/language/emit_check.py --coverage [--out docs/lab/emit_coverage.md] [--limit SECONDS] [--refusals-only] [--reuse LOG...] PATH...
    python tools/language/emit_check.py --survey [PATH...]

For each world: the reference engine's state after every step must lie inside each back end's enclosure, and each watch
must fire inside the back end's window, or the back end's window lie inside the reference's (which adds the declared
error of its integrator). Prints the wall time of each back end (the C build is made before the clock
starts), the speed-up over the reference, and the enclosures' widths at the stop. With --skip-reference-time the
reference's time is that of its run with the watches, which includes the stages before the run. With --coverage every
program under the given folders is emitted or refused with its reason and each emitted world is checked, optionally
writing a Markdown table to --out. With --survey every program under the given folders (worlds/ by default) is checked
and emitted, printing one line per program and counts by reason and by tier. Runs under CPython and pypy3.
"""

from __future__ import annotations

import argparse
import ast
import collections
import hashlib
import platform
import re
import signal
import sys
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT))
sys.path.insert(0, str(ROOT / "tools"))

from simulation.language.codegen import emit, emit_targets  # noqa: E402
from simulation.language import pipeline
from simulation.language.analysis import run as R  # noqa: E402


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
        from simulation.language.analysis import answers as A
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


class _Late(Exception):
    pass


def _alarm(signum, frame):
    raise _Late()


def _programs(paths, skip_parts=False):
    out = []
    for p in paths:
        p = Path(p)
        if p.is_dir():
            found = sorted(p.rglob("*.scene"))
            if skip_parts:
                found = [x for x in found if "parts" not in x.parts]
            out += found
        else:
            out.append(p)
    return out


def _reason_class(reason):
    """The reason without the numbers and names of one world, for the counts."""
    text = re.sub(r"\{.*", "{...}", reason)
    text = re.sub(r"'[^']*'", "'...'", text)
    text = re.sub(r"\b(the variable|the watch|on) \S+", r"\1 ...", text)
    return text[:150]


def _coverage_one(path, refusals_only, reused):
    text = path.read_text(encoding="utf-8")
    checked = pipeline.check(text, file=str(path), folder=path.parent)
    if checked.form is None:
        return {"status": "error", "reason": "the program has an error (check stage)"}
    try:
        made = emit.emit_form(checked.form, path.stem)
    except emit.NotEmitted as refused:
        return {"status": "refused", "reason": str(refused)}
    key = hashlib.sha256(made.source_key().encode()).hexdigest()[:16]
    if refusals_only:
        return {"status": "emitted", "key": key}
    if key in reused:  # the same emitted program, checked by an earlier run
        return dict(reused[key])
    _, ref_wall, _, rows = check(path, ["emitted-py", "emitted-c"], False)
    row = {"status": "emitted", "key": key, "steps": rows[0][2], "ref": ref_wall}
    for backend, wall, steps, outside, worst, widest, rel, fired in rows:
        tag = "py" if backend == "emitted-py" else "c"
        row[tag] = wall
        row[tag + "_outside"] = outside
        row[tag + "_rel"] = rel
        row[tag + "_watch"] = all(f.endswith(("inside", "within")) for f in fired)
    return row


def _coverage_table(results):
    lines = ["| program | emitted, or the reason | steps | holds (Python, C) | speed-up Python | speed-up C |",
             "|---|---|---|---|---|---|"]
    for path, r in results:
        name = str(path.relative_to(ROOT)) if path.is_absolute() else str(path)
        if r["status"] != "emitted":
            lines.append(f"| `{name}` | {r['status']}: {r['reason'].replace('|', '/')} | | | | |")
            continue
        if "py" not in r:
            lines.append(f"| `{name}` | emitted | | | | |")
            continue
        holds = ", ".join("yes" if r[k + "_outside"] == 0 and r[k + "_watch"] else
                          f"no ({r[k + '_outside']} outside)" for k in ("py", "c"))
        lines.append(f"| `{name}` | emitted | {r['steps']} | {holds} | {r['ref'] / r['py']:.1f} | "
                     f"{r['ref'] / r['c']:.0f} |")
    return lines


def _coverage_counts(results):
    by = collections.Counter()
    for _, r in results:
        if r["status"] == "emitted":
            by["emitted"] += 1
        else:
            by[f"{r['status']}: {_reason_class(r['reason'])}"] += 1
    return by


def run_coverage(paths, out=None, limit=300.0, refusals_only=False, reuse=()):
    reused = {}
    for log in reuse:
        for line in Path(log).read_text(encoding="utf-8").splitlines():
            if "'key'" in line and "'py'" in line and line.rstrip().endswith("}"):
                row = ast.literal_eval(line[line.index("{"):])
                reused[row["key"]] = dict(row, status="emitted")
    signal.signal(signal.SIGALRM, _alarm)
    results = []
    for path in _programs(paths):
        path = path.resolve()
        start = time.perf_counter()
        signal.setitimer(signal.ITIMER_REAL, limit)
        try:
            r = _coverage_one(path, refusals_only, reused)
        except _Late:
            r = {"status": "timed out", "reason": f"longer than {limit:.0f} s"}
        except Exception as failed:  # a failure of a stage is a row of the table
            r = {"status": "failed", "reason": f"{type(failed).__name__}: {failed}"[:200]}
        finally:
            signal.setitimer(signal.ITIMER_REAL, 0)
        results.append((path, r))
        print(f"{path.relative_to(ROOT)}  {time.perf_counter() - start:.1f}s  {r['status']}  "
              f"{r.get('reason', '')[:120]}  {({k: v for k, v in r.items() if k not in ('status', 'reason')})}",
              flush=True)
    by = _coverage_counts(results)
    print("\ncounts")
    for reason, n in by.most_common():
        print(f"{n:5d}  {reason}")
    if out:
        lines = ["## The counts", "", "| programs | emitted, or the reason |", "|---|---|"]
        lines += [f"| {n} | {reason.replace('|', '/')} |" for reason, n in by.most_common()]
        lines += ["", "## The table", ""] + _coverage_table(results)
        Path(out).write_text("\n".join(lines) + "\n", encoding="utf-8")
    return 0


def _survey_one(path):
    """('emitted', method) or (kind, reason)."""
    text = path.read_text(encoding="utf-8")
    try:
        checked = pipeline.check(text, file=str(path), folder=path.parent)
    except Exception as failure:  # noqa: BLE001 - a survey records every failure
        return "check", f"{type(failure).__name__}: {failure}"
    if checked.errors or checked.form is None:
        return "check", "the program does not check"
    try:
        made = emit.emit_form(checked.form, path.stem)
    except emit.NotEmitted as waiting:
        return "waiting", str(waiting)
    except Exception as failure:  # noqa: BLE001
        return "error", f"{type(failure).__name__}: {failure}"
    return "emitted", made.method


def _tier_of(path):
    m = re.search(r"^tier\s+(\S+)", path.read_text(encoding="utf-8"), re.M)
    return m.group(1) if m else "-"


def _short_reason(reason):
    return re.sub(r"\d+(\.\d+)?", "N", reason)[:110]


def run_survey(paths):
    counts, by_tier = collections.Counter(), collections.defaultdict(collections.Counter)
    for path in _programs(paths, skip_parts=True):
        kind, reason = _survey_one(path)
        tier = _tier_of(path)
        by_tier[tier][kind] += 1
        counts[(kind, _short_reason(reason) if kind != "emitted" else reason)] += 1
        print(f"{path.relative_to(ROOT) if path.is_absolute() else path}  tier {tier}  {kind}  {reason[:160]}")
    print()
    for (kind, reason), n in counts.most_common():
        print(f"{n:4d}  {kind}  {reason}")
    print()
    for tier in sorted(by_tier, key=lambda t: (len(t), t)):
        print(f"tier {tier}: " + ", ".join(f"{k} {n}" for k, n in sorted(by_tier[tier].items())))
    return 0


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    parser.add_argument("files", nargs="*")
    parser.add_argument("--backends", default="emitted-py,emitted-c")
    parser.add_argument("--skip-reference-time", action="store_true")
    parser.add_argument("--coverage", action="store_true", help="emit or refuse every program and check each emitted world")
    parser.add_argument("--out", default=None, help="write the coverage Markdown table to FILE (--coverage)")
    parser.add_argument("--limit", type=float, default=300.0, help="seconds a program may take (--coverage)")
    parser.add_argument("--refusals-only", action="store_true", help="check emit refusals without running (--coverage)")
    parser.add_argument("--reuse", nargs="*", default=[], help="logs of earlier runs: a row whose key matches is kept (--coverage)")
    parser.add_argument("--survey", action="store_true", help="print whether each program emits with counts by reason and tier")
    args = parser.parse_args(argv)
    if args.coverage and args.survey:
        parser.error("choose one of --coverage or --survey")
    if args.survey:
        return run_survey(args.files or [str(ROOT / "worlds")])
    if args.coverage:
        if not args.files:
            parser.error("the following arguments are required: files")
        return run_coverage(args.files, out=args.out, limit=args.limit,
                            refusals_only=args.refusals_only, reuse=args.reuse)
    if not args.files:
        parser.error("the following arguments are required: files")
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
