"""The compare_runs snapshot of a git ref, made once per commit and shared by every worktree.

    python tools/bench/base_snapshot.py origin/stop01/integration      prints the snapshot's path

A gate compares a branch with its base (`python tools/bench/compare_runs.py --against <path>`). Each agent
used to archive the base and snapshot all of its presets itself, so on 2026-11-30 the same base was
snapshotted by several agents at once. The snapshot of a commit never changes, so it is kept at
~/.cache/physics-engine-gates/snapshots/<sha>.json; the first caller makes it (through
tools/queue_run.py, under a lock per commit) and later callers read it.
"""

import fcntl
import subprocess
import sys
import tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
CACHE = Path.home() / ".cache" / "physics-engine-gates" / "snapshots"
PYTHON = "/opt/anaconda3/envs/physics-engine/bin/python"


def main():
    if len(sys.argv) != 2:
        sys.exit("usage: base_snapshot.py <git ref>")
    sha = subprocess.run(["git", "rev-parse", sys.argv[1]], cwd=ROOT, capture_output=True, text=True,
                         check=True).stdout.strip()
    CACHE.mkdir(parents=True, exist_ok=True)
    target = CACHE / f"{sha}.json"
    with open(CACHE / f"{sha}.lock", "w") as lock:
        fcntl.flock(lock, fcntl.LOCK_EX)  # a second caller waits for the first one's snapshot
        if not target.exists():
            with tempfile.TemporaryDirectory() as tree:
                archive = subprocess.Popen(["git", "archive", sha], cwd=ROOT, stdout=subprocess.PIPE)
                subprocess.run(["tar", "-x", "-C", tree], stdin=archive.stdout, check=True)
                archive.wait()
                partial = CACHE / f"{sha}.partial.json"
                code = subprocess.call([PYTHON, str(ROOT / "tools" / "queue_run.py"), "--", PYTHON,
                                        "tools/bench/compare_runs.py", "write", str(partial)], cwd=tree)
                if code != 0 or not partial.exists():
                    sys.exit(f"base_snapshot: the snapshot of {sha} failed (exit {code})")
                partial.rename(target)
    print(target)


if __name__ == "__main__":
    main()
