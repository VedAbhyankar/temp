"""The test suite sharded by measured duration, run as several pytest processes.

Pytest is the suite's only test dependency (the spec's Engineering Conventions), so the
parallelism is several processes over groups of files; a plugin is left out. Each file of
`tests/` is given its measured CPU seconds in `tools/test_durations.json`; the files are dealt
out to the shards longest first, each to the shard with the least so far, so the shards' totals
come out close. A file the table does not know yet is taken to last `UNKNOWN` seconds, until
`--record` measures it.

    tools/test.sh --parallel [N]                every test in N processes (default: the cores)
    tools/test.sh --parallel 4 -k curl          pytest's arguments follow, as in test.sh
    tools/test.sh --parallel 4 tests/test_tier0*.py   only these files, dealt out the same way
    python tools/bench/test_parallel.py --shard 3/8   only the third of 8 shards, in this process
                                                (what a CI job runs)
    python tools/bench/test_parallel.py --list 8      each of 8 shards, its files and seconds
    tools/test.sh --parallel 4 --record         measure each file, alone in its own process,
                                                and rewrite the table (as long as the suite)

The table holds CPU seconds, user and system, the files' processes and their children
included, so that a busy machine does not skew it. The exit status is 0 when every shard
passed, else the first failing shard's pytest status. Standard library only; it computes no
physics.
"""

import argparse
import json
import os
import subprocess
import sys
import tempfile
import time
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
TESTS = ROOT / "tests"
DURATIONS = ROOT / "tools" / "test_durations.json"
UNKNOWN = 10.0  # seconds assumed for a test file the table has not measured
NOTHING_COLLECTED = 5  # pytest's status for a shard none of whose tests a -k kept


def test_files():
    """Every test module of tests/, by name."""
    return sorted(path.name for path in TESTS.glob("test_*.py"))


def load_durations(path=DURATIONS):
    try:
        return json.loads(path.read_text(encoding="utf-8"))
    except FileNotFoundError:
        return {}


def shards(count, files=None, durations=None):
    """The files dealt into `count` shards, longest first, each to the shard with the least
    seconds so far; a list of (seconds, [file names]) with every file in exactly one."""
    files = test_files() if files is None else files
    durations = load_durations() if durations is None else durations
    cost = {name: float(durations.get(name, UNKNOWN)) for name in files}
    bins = [[0.0, []] for _ in range(count)]
    for name in sorted(files, key=lambda name: (-cost[name], name)):
        lightest = min(bins, key=lambda each: (each[0], len(each[1])))
        lightest[0] += cost[name]
        lightest[1].append(name)
    return [(seconds, sorted(names)) for seconds, names in bins]


def pytest_command(names, extra=()):
    command = [sys.executable, "-m", "pytest", "-p", "no:cacheprovider", "-q"]
    return command + [f"tests/{name}" for name in names] + list(extra)


def test_environment():
    """The settings tools/test.sh gives pytest, for a run started without it."""
    env = dict(os.environ)
    env.setdefault("QT_QPA_PLATFORM", "offscreen")
    env.setdefault("PYTHONDONTWRITEBYTECODE", "1")
    return env


def launch(names, extra, log):
    """pytest over `names`, its output to `log`; (exit status, CPU seconds, wall seconds)."""
    started = time.monotonic()
    process = subprocess.Popen(
        pytest_command(names, extra),
        cwd=ROOT, env=test_environment(), stdout=log, stderr=subprocess.STDOUT,
    )  # fmt: skip
    _, word, usage = os.wait4(process.pid, 0)  # the CPU seconds of it and of its children
    process.returncode = code = os.waitstatus_to_exitcode(word)
    return code, usage.ru_utime + usage.ru_stime, time.monotonic() - started


def run_shard(index, count, extra):
    """One shard in this process; pytest's exit status."""
    names = shards(count)[index - 1][1]
    if not names:
        print(f"shard {index}/{count} has no files")
        return 0
    return subprocess.call(pytest_command(names, extra), cwd=ROOT, env=test_environment())


def split_files(extra):
    """The test files named among pytest's arguments (tests/test_x.py, as the shell expands a
    pattern), and the other arguments; no files named means every file."""
    files, rest = [], []
    for word in extra:
        path = Path(word).resolve()
        if not word.startswith("-") and path.suffix == ".py" and path.parent == TESTS:
            files.append(path.name)
        else:
            rest.append(word)
    return files or None, rest


def run_parallel(count, extra):
    """The test files named in `extra` (every file when none is) in `count` pytest processes,
    one thread waiting on each; the status."""
    files, extra = split_files(extra)
    plan = [(seconds, names) for seconds, names in shards(count, files) if names]
    started = time.monotonic()
    with tempfile.TemporaryDirectory() as scratch:

        def work(item):
            index, (_, names) = item
            with open(Path(scratch) / f"shard{index}.log", "w+", encoding="utf-8") as log:
                result = launch(names, extra, log)
                log.seek(0)
                return result, log.read().rstrip().splitlines()

        with ThreadPoolExecutor(max_workers=len(plan)) as pool:
            done = list(pool.map(work, enumerate(plan, start=1)))
    status = 0
    for index, ((_, names), ((code, _, _), output)) in enumerate(zip(plan, done), start=1):
        code = 0 if code == NOTHING_COLLECTED and extra else code
        print(f"--- shard {index}/{len(plan)}: {len(names)} files, exit {code} ---")
        print("\n".join(output if code else output[-1:]))
        status = status or code
    print("\nshard  files  expected(s)  cpu(s)  wall(s)  exit  result")
    for index, ((expected, names), ((code, cpu, wall), output)) in enumerate(
        zip(plan, done), start=1
    ):
        print(
            f"{index:>5}  {len(names):>5}  {expected:>11.0f}  {cpu:>6.0f}  {wall:>7.0f}"
            f"  {code:>4}  {output[-1] if output else ''}"
        )
    cpu_all = sum(result[0][1] for result in done)
    print(
        f"{len(plan)} processes: {time.monotonic() - started:.0f} s in all, "
        f"{cpu_all:.0f} s of CPU; exit {status}"
    )
    return status


def record(count, extra):
    """Each test file alone in its own pytest process, `count` at a time; its CPU seconds
    written to the table of durations. The status is 0 when every file passed."""
    names = test_files()
    seconds, failed = {}, []

    def measure(name):
        with open(os.devnull, "w", encoding="utf-8") as nowhere:
            code, cpu, _ = launch([name], extra, nowhere)
        return name, code, cpu

    # the long files first, so that no one of them starts last
    known = load_durations()
    names.sort(key=lambda name: -known.get(name, UNKNOWN))
    with ThreadPoolExecutor(max_workers=count) as pool:
        for name, code, cpu in pool.map(measure, names):
            seconds[name] = round(cpu, 1)
            if code:
                failed.append(f"{name} (exit {code})")
            print(f"{name:<52} {cpu:>7.1f} s  exit {code}", flush=True)
    DURATIONS.write_text(json.dumps(seconds, indent=1, sort_keys=True) + "\n", encoding="utf-8")
    print(f"recorded {len(seconds)} files, {sum(seconds.values()):.0f} s, in {DURATIONS.name}")
    if failed:
        print("failed: " + ", ".join(failed))
    return 1 if failed else 0


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    parser.add_argument("-j", "--jobs", type=int, default=os.cpu_count() or 1)
    parser.add_argument("--shard", metavar="I/K", help="run only shard I of K, in this process")
    parser.add_argument("--list", type=int, metavar="K", help="print the K shards and exit")
    parser.add_argument("--record", action="store_true", help="rewrite the table of durations")
    args, extra = parser.parse_known_args(argv)
    extra = [word for word in extra if word != "--"]
    if args.list:
        for index, (seconds, names) in enumerate(shards(args.list), start=1):
            print(f"shard {index}/{args.list}: {seconds:.0f} s, {len(names)} files")
            print("  " + " ".join(names))
        return 0
    if args.shard:
        index, count = (int(part) for part in args.shard.split("/"))
        if not 1 <= index <= count:
            parser.error("--shard I/K needs 1 <= I <= K")
        return run_shard(index, count, extra)
    if args.record:
        return record(max(1, args.jobs), extra)
    return run_parallel(max(1, args.jobs), extra)


if __name__ == "__main__":
    sys.exit(main())
