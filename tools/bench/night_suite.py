"""The whole test suite in one night, one pytest process per test file, with progress on disk.

Started detached (docs/guides/agent-operations.md, sections 1 to 3):

    nohup caffeinate -i /opt/anaconda3/envs/physics-engine/bin/python tools/bench/night_suite.py > /dev/null 2>&1 & disown

Each test file runs in its own pytest process, N at a time (default 8 of the machine's 10 cores), files with
the longest measured time first and files never measured before them. A file that runs past its time limit
(default 240 minutes) or past its memory cap (default 3 GB resident, the process tree summed) is killed and
recorded, so no single file can hold the night. Everything goes to logs/night_<stamp>/:

    status.txt    rewritten every 30 s: files done, running (with their minutes), left, elapsed, the estimate
    progress.tsv  one line per finished file: file, outcome, seconds, peak MB, pytest's summary line
    files/        each file's full pytest output
    summary.md    at the end: every failure by test id, every file killed, the 25 longest files
    durations.json  each file's measured seconds, to replace tools/test_durations.json after review
    DONE          written last, holding the exit code

Arguments: --workers N, --limit MINUTES, --cap-mb MB, --only GLOB (a subset, for a trial run), --exclude GLOB, and -m EXPR
(pytest's marker expression). The default suite is `tools/test.sh --parallel 8 -m "not slow"`; the night
runs the rest, `-m slow` (tools/README.md, "The suite by day and by night"), and files with no slow test
finish at once as "no tests". Under -m the files are ordered by tools/night_durations.json, the seconds of
each file with every test run (the whole run of 2026-10-25), because test_durations.json holds the default
suite's seconds, in which a file of mostly slow tests looks short.
"""

import argparse
import fnmatch
import json
import os
import re
import subprocess
import sys
import threading
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
# Under -m, a file with hours of tests is dealt out to this many processes, each running the slice
# of its marked tests that PREVIEW_SHARD=i/n names (tests/conftest.py); the job is "file@i/n".
SHARDED = {"test_lessons.py": 8}
PYTHON = os.environ.get("PYTHON", "/opt/anaconda3/envs/physics-engine/bin/python")
SUMMARY = re.compile(r"^=*\s*(\d+ (?:passed|failed|error|skipped|xfailed|xpassed|deselected).*?)\s*=*$")
FAILED = re.compile(r"^(FAILED|ERROR) (\S+)")


def tree_rss_mb(pid):
    """The resident memory of a process and all its descendants, in MB, read from ps."""
    out = subprocess.run(["ps", "-A", "-o", "pid=,ppid=,rss="], capture_output=True, text=True).stdout
    children, rss = {}, {}
    for row in out.splitlines():
        parts = row.split()
        if len(parts) != 3:
            continue
        p, pp, r = (int(x) for x in parts)
        children.setdefault(pp, []).append(p)
        rss[p] = r
    total, stack = 0, [pid]
    while stack:
        p = stack.pop()
        total += rss.get(p, 0)
        stack.extend(children.get(p, []))
    return total / 1024


def kill_tree(pid):
    out = subprocess.run(["ps", "-A", "-o", "pid=,ppid="], capture_output=True, text=True).stdout
    children = {}
    for row in out.splitlines():
        parts = row.split()
        if len(parts) == 2:
            children.setdefault(int(parts[1]), []).append(int(parts[0]))
    order, stack = [], [pid]
    while stack:
        p = stack.pop()
        order.append(p)
        stack.extend(children.get(p, []))
    for p in reversed(order):
        try:
            os.kill(p, 9)
        except ProcessLookupError:
            pass


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--workers", type=int, default=8)
    ap.add_argument("--limit", type=float, default=240.0, help="minutes a file may run")
    ap.add_argument("--cap-mb", type=float, default=3072.0, help="resident MB a file's process tree may hold")
    ap.add_argument("--only", default="test_*.py", help="a glob of test files, for a trial run")
    ap.add_argument("--exclude", default=None, help="a glob of test files to leave out (the CI night runs test_lessons.py apart)")
    ap.add_argument("-m", dest="marker", default=None, help="pytest's marker expression, e.g. slow")
    args = ap.parse_args()

    stamp = time.strftime("%Y%m%d_%H%M%S")
    out = ROOT / "logs" / f"night_{stamp}"
    (out / "files").mkdir(parents=True)
    table = "night_durations.json" if args.marker else "test_durations.json"
    known = json.loads((ROOT / "tools" / table).read_text())
    files = sorted(p.name for p in (ROOT / "tests").glob("test_*.py") if fnmatch.fnmatch(p.name, args.only)
                   and not (args.exclude and fnmatch.fnmatch(p.name, args.exclude)))
    if args.marker:
        files = [f"{f}@{i}/{SHARDED[f]}" if f in SHARDED else f for f in files for i in range(SHARDED.get(f, 1))]
    files.sort(key=lambda f: -known.get(f.partition("@")[0], 1e9))  # never measured first, then longest first
    env = dict(os.environ, QT_QPA_PLATFORM="offscreen", PYTHONDONTWRITEBYTECODE="1",
               PATH="/opt/homebrew/bin:" + os.environ.get("PATH", ""))
    (out / "marker.txt").write_text((args.marker or "") + "\n")
    commit = subprocess.run(["git", "rev-parse", "--short", "HEAD"], cwd=ROOT, capture_output=True,
                            text=True).stdout.strip()

    queue, lock = list(files), threading.Lock()
    running, results = {}, []
    start = time.time()

    def worker():
        while True:
            with lock:
                if not queue:
                    return
                name = queue.pop(0)
            file, _, shard = name.partition("@")
            log = out / "files" / (file[:-3] + (f"_{shard.replace('/', 'of')}" if shard else "") + ".log")
            t0 = time.time()
            with open(log, "w") as fh:
                command = [PYTHON, "-m", "pytest", "-p", "no:cacheprovider", "-q", "-rfE", f"tests/{file}"]
                command += ["-m", args.marker] if args.marker else []
                proc = subprocess.Popen(command, cwd=ROOT, env=dict(env, **({"PREVIEW_SHARD": shard} if shard else {})), stdout=fh,
                                        stderr=subprocess.STDOUT)
            with lock:
                running[name] = (proc.pid, t0)
            peak, outcome = 0.0, None
            while proc.poll() is None:
                time.sleep(5)
                mb = tree_rss_mb(proc.pid)
                peak = max(peak, mb)
                if mb > args.cap_mb:
                    outcome = "MEMKILL"
                elif time.time() - t0 > args.limit * 60:
                    outcome = "TIMEOUT"
                if outcome:
                    kill_tree(proc.pid)
                    proc.wait()
                    break
            seconds = time.time() - t0
            text = log.read_text(errors="replace")
            summary = next((m.group(1) for line in reversed(text.splitlines())
                            if (m := SUMMARY.match(line.strip()))), "")
            failed = [m.group(2) for line in text.splitlines() if (m := FAILED.match(line))]
            if outcome is None:
                outcome = {0: "pass", 5: "no tests"}.get(proc.returncode, "FAIL")
            with lock:
                running.pop(name, None)
                results.append((name, outcome, seconds, peak, summary, failed))
                with open(out / "progress.tsv", "a") as fh:
                    fh.write(f"{name}\t{outcome}\t{seconds:.0f}\t{peak:.0f}\t{summary}\n")

    def status():
        while True:
            with lock:
                done = len(results)
                now = time.time()
                lines = [f"commit {commit}; started {time.strftime('%H:%M', time.localtime(start))}; "
                         f"elapsed {(now - start) / 60:.0f} min",
                         f"files: {done} done, {len(running)} running, {len(queue)} waiting, {len(files)} in all",
                         f"not passing so far: {sum(1 for r in results if r[1] != 'pass')}"]
                done_s = sum(r[2] for r in results)
                if done:
                    rate = done_s / done
                    left = rate * (len(queue) + len(running)) / args.workers
                    lines.append(f"estimate: about {left / 60:.0f} min more (mean {rate / 60:.1f} min a file, "
                                 f"{args.workers} workers; an estimate from the files done so far)")
                lines.append("running:")
                lines += [f"  {n}  {(now - t0) / 60:.0f} min" for n, (_, t0) in sorted(running.items())]
            (out / "status.txt").write_text("\n".join(lines) + "\n")
            if not any(t.is_alive() for t in threads):
                return
            time.sleep(30)

    threads = [threading.Thread(target=worker) for _ in range(args.workers)]
    for t in threads:
        t.start()
    st = threading.Thread(target=status)
    st.start()
    for t in threads:
        t.join()
    st.join()

    bad = [r for r in results if r[1] != "pass"]
    rows = sorted(results, key=lambda r: -r[2])
    md = [f"# Night suite {stamp} on {commit}", "",
          f"{len(files)} files in {(time.time() - start) / 60:.0f} min with {args.workers} workers; "
          f"{len(bad)} not passing.", "", "## Not passing", ""]
    for name, outcome, seconds, peak, summary, failed in sorted(bad):
        md.append(f"- {name}: {outcome}, {seconds / 60:.1f} min, {summary}")
        md += [f"  - {f}" for f in failed]
    md += ["", "## The 25 longest files", "", "| file | min | peak MB | outcome |", "| --- | --- | --- | --- |"]
    md += [f"| {r[0]} | {r[2] / 60:.1f} | {r[3]:.0f} | {r[1]} |" for r in rows[:25]]
    (out / "summary.md").write_text("\n".join(md) + "\n")
    (out / "durations.json").write_text(json.dumps({r[0]: round(r[2], 1) for r in rows}, indent=0) + "\n")
    code = 1 if bad else 0
    (out / "DONE").write_text(f"exit {code}\n")
    return code


if __name__ == "__main__":
    sys.exit(main())
