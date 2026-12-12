"""The emit stage's coverage: every program emitted or refused with its reason, and each emitted world checked.

    python tools/emit_coverage.py [--out docs/lab/emit_coverage.md] [--limit SECONDS] [--refusals-only] FOLDER_OR_FILE...

For each program: the check stage, then the emit stage. A refusal records the NotEmitted reason. An emitted world
runs on the reference engine and on each back end (tools/emit_check.py); the row gives whether the reference's state
lies inside each back end's enclosure after every step, and the speed-up of each back end over the reference. Each
emitted program has a key, the hash of its code; --reuse keeps the row of a key that an earlier run's log holds. The
reference's wall time is the time of its run with its watches (no second run). A world that takes longer than the
limit is recorded as timed out. The table and the counts by reason go to the Markdown file.
"""

from __future__ import annotations

import argparse
import ast
import collections
import hashlib
import re
import signal
import sys
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
sys.path.insert(0, str(ROOT / "tools"))

from simulation.language import emit, pipeline  # noqa: E402

import emit_check  # noqa: E402


reused = {}  # emitted program's key -> its row, from the logs of earlier runs (--reuse)


class _Late(Exception):
    pass


def _alarm(signum, frame):
    raise _Late()


def programs(paths):
    out = []
    for p in paths:
        p = Path(p)
        out += sorted(p.rglob("*.scene")) if p.is_dir() else [p]
    return out


def reason_class(reason):
    """The reason without the numbers and names of one world, for the counts."""
    text = re.sub(r"\{.*", "{...}", reason)
    text = re.sub(r"'[^']*'", "'...'", text)
    text = re.sub(r"\b(the variable|the watch|on) \S+", r"\1 ...", text)
    return text[:150]


def one(path, refusals_only):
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
    emitted, ref_wall, emit_wall, rows = emit_check.check(path, ["emitted-py", "emitted-c"], False)
    row = {"status": "emitted", "key": key, "steps": rows[0][2], "ref": ref_wall}
    for backend, wall, steps, outside, worst, widest, rel, fired in rows:
        key = "py" if backend == "emitted-py" else "c"
        row[key] = wall
        row[key + "_outside"] = outside
        row[key + "_rel"] = rel
        row[key + "_watch"] = all(f.endswith(("inside", "within")) for f in fired)
    return row


def table(results, roots):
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


def counts(results):
    by = collections.Counter()
    for _, r in results:
        if r["status"] == "emitted":
            by["emitted"] += 1
        else:
            by[f"{r['status']}: {reason_class(r['reason'])}"] += 1
    return by


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    parser.add_argument("paths", nargs="+")
    parser.add_argument("--out", default=None)
    parser.add_argument("--limit", type=float, default=300.0)
    parser.add_argument("--refusals-only", action="store_true")
    parser.add_argument("--reuse", nargs="*", default=[], help="logs of earlier runs: a row whose key matches is kept")
    args = parser.parse_args(argv)
    for log in args.reuse:
        for line in Path(log).read_text(encoding="utf-8").splitlines():
            if "'key'" in line and "'py'" in line and line.rstrip().endswith("}"):
                row = ast.literal_eval(line[line.index("{"):])
                reused[row["key"]] = dict(row, status="emitted")
    signal.signal(signal.SIGALRM, _alarm)
    results = []
    for path in programs(args.paths):
        path = path.resolve()
        start = time.perf_counter()
        signal.setitimer(signal.ITIMER_REAL, args.limit)
        try:
            r = one(path, args.refusals_only)
        except _Late:
            r = {"status": "timed out", "reason": f"longer than {args.limit:.0f} s"}
        except Exception as failed:  # a failure of a stage is a row of the table
            r = {"status": "failed", "reason": f"{type(failed).__name__}: {failed}"[:200]}
        finally:
            signal.setitimer(signal.ITIMER_REAL, 0)
        results.append((path, r))
        print(f"{path.relative_to(ROOT)}  {time.perf_counter() - start:.1f}s  {r['status']}  "
              f"{r.get('reason', '')[:120]}  {({k: v for k, v in r.items() if k not in ('status', 'reason')})}",
              flush=True)
    by = counts(results)
    print("\ncounts")
    for reason, n in by.most_common():
        print(f"{n:5d}  {reason}")
    if args.out:
        out = ["## The counts", "", "| programs | emitted, or the reason |", "|---|---|"]
        out += [f"| {n} | {reason.replace('|', '/')} |" for reason, n in by.most_common()]
        out += ["", "## The table", ""] + table(results, args.paths)
        Path(args.out).write_text("\n".join(out) + "\n", encoding="utf-8")
    return 0


if __name__ == "__main__":
    sys.exit(main())
