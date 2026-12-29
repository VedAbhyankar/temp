"""Run a heavy command (a gate: compare_runs, a test suite, language_coverage, a film) in one of a few
machine-wide slots, waiting for a free one, so parallel agents do not run their gates all at once.

    python tools/queue_run.py [--slots 2] -- python tools/bench/compare_runs.py ...

Every worktree shares the slots: lock files in ~/.cache/physics-engine-gates/, held with fcntl for
the command's life and freed when it exits, killed or not. The wait and the run are logged to stderr.
On 2026-11-30 ten agents ran their gates together and the load average reached 190 on ten cores, so
each gate ran many times slower than alone.
"""

import argparse
import fcntl
import os
import subprocess
import sys
import time
from pathlib import Path

SLOTS = Path.home() / ".cache" / "physics-engine-gates"


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--slots", type=int, default=3)
    ap.add_argument("command", nargs=argparse.REMAINDER)
    args = ap.parse_args()
    command = args.command[1:] if args.command[:1] == ["--"] else args.command
    if not command:
        ap.error("no command given")
    SLOTS.mkdir(parents=True, exist_ok=True)
    start = time.time()
    while True:
        for i in range(args.slots):
            handle = open(SLOTS / f"slot{i}.lock", "a")  # "a": a waiter's open leaves the holder's line
            try:
                fcntl.flock(handle, fcntl.LOCK_EX | fcntl.LOCK_NB)
            except BlockingIOError:
                handle.close()
                continue
            handle.truncate(0)
            handle.write(f"{os.getpid()} {os.getcwd()} {' '.join(command)}\n")
            handle.flush()
            print(f"queue_run: slot {i} after {time.time() - start:.0f} s waiting", file=sys.stderr)
            try:
                return subprocess.call(command)
            finally:
                fcntl.flock(handle, fcntl.LOCK_UN)
                handle.close()
        time.sleep(10)


if __name__ == "__main__":
    sys.exit(main())
