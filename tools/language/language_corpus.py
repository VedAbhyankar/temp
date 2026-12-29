"""Sprint B36 of docs/project/plans/language_spec.md (Q7, section 10.7): the corpus run.

    python tools/language/language_corpus.py records [--tier T ...] [--root DIR] [--commit SHA] [--out FILE]
    python tools/language/language_corpus.py base [REF]
    python tools/language/language_corpus.py page RECORDS [--base FILE] [--out FILE]

records runs every program of tests/language/corpus/tierT/ through the new compiler (simulation/language): check,
lower, then run to its stop. Each program has one record: whether it was checked (no error in its parse, expansion or
checks), lowered (its form is made) and ran (the run reached its stop); where a stage failed, the first error's code,
its span (FILE:LINE:FIRST-LAST) and its message; and the seconds it took. A program the compiler does not lower yet has
the code `waiting` and the compiler's reason in its message; the pipeline's wait is no error. A failure of
the compiler is E901 (E7); a failure of the run that is not an error of E1 is `unstopped`; a program that takes more than
--limit seconds (180 by default) is `timed out`, and the run is stopped there. --tier filters by tier (`1`, `tier1` or
`11a`), repeatable. Progress goes to stderr, one line a program, so a detached run has a log.

base REF prints the path of the records of REF's commit. They are made once per commit, through tools/queue_run.py and
under a lock per commit, and kept in ~/.cache/physics-engine-gates/language/<sha>.json, as tools/bench/base_snapshot.py keeps
the snapshots of compare_runs: the first caller makes them, later callers read them.

page writes docs/lab/language_corpus.md from a records file: a table by tier in tier order (programs, checked, lowered,
ran, failed, and the failures by code). With --base, a column counts the programs whose record moved since the base
commit (Q7's comparison). The page holds no times, so it changes only when a record changes.

Standard library and the sibling modules of simulation/language, which records() imports from --root (default: the
tree this file is in). Stdlib only in this file.
"""

from __future__ import annotations

import argparse
import fcntl
import json
import re
import signal
import subprocess
import sys
import tempfile
import time
from collections import Counter
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
CACHE = Path.home() / ".cache" / "physics-engine-gates" / "language"
PYTHON = "/opt/anaconda3/envs/physics-engine/bin/python"
PAGE = ROOT / "docs" / "lab" / "language_corpus.md"
CUT_OVER = frozenset({"0", "1", "2", "3", "4", "5", "6", "7"})
WORLDS = ROOT / "worlds"
CORPUS = ROOT / "tests" / "language" / "corpus"
WAITING = "waiting"
UNSTOPPED = "unstopped"
TIMEOUT = "timed out"
LIMIT = 180  # seconds a program may take before its record is `timed out`
UNITS = {"s": 1.0, "ms": 1e-3}
STEP = re.compile(r"^step\s+([0-9.eE+-]+)\s*(s|ms)\s*$", re.MULTILINE)
STOP = re.compile(r"^stop at\s+([0-9.eE+-]+)\s*(s|ms)\b", re.MULTILINE)
TIER_NAME = re.compile(r"^tier(\d+)([a-z]?)$")
OUTCOME_KEYS = ("checked", "lowered", "ran", "code")
TIMED_OUT = TIMEOUT


def tier_key(name: str) -> tuple:
    """The tier's place in the order of the tiers: tier 2 before 10, 11a before 11b, 11d before 12."""
    match = TIER_NAME.match(name)
    if match is None:
        raise ValueError(f"not a tier folder: {name}")
    return int(match.group(1)), match.group(2)


def normal_tier(text: str) -> str:
    """`1`, `tier1`, `11a` and `tier11a` name the folder tier1 and tier11a."""
    text = text.strip().lower()
    return text if text.startswith("tier") else f"tier{text}"


def tier_dir(tier: str, root: Path = ROOT) -> Path:
    """The tier folder: worlds/tierT for cut-over tiers (0 to 7), else tests/language/corpus/tierT."""
    name = normal_tier(tier)
    label = name.removeprefix("tier")
    worlds_dir = root / "worlds" / name
    corpus_dir = root / "tests" / "language" / "corpus" / name
    if label in CUT_OVER and worlds_dir.is_dir():
        return worlds_dir
    if corpus_dir.is_dir():
        return corpus_dir
    if worlds_dir.is_dir():
        return worlds_dir
    return corpus_dir


def corpus_folders(corpus: Path, tiers=(), worlds: Path | None = None) -> list:
    """The tier folders in tier order, filtered to `tiers` when given.

    Cut-over tiers (0 to 7) come from `worlds/tierT/` when present; later tiers come from `corpus/tierT/`."""
    wanted = {normal_tier(t) for t in tiers}
    if worlds is None and corpus.parts[-3:] == ("tests", "language", "corpus"):
        candidate = corpus.parents[2] / "worlds"
        if candidate.is_dir():
            worlds = candidate
    by_name = {}
    if corpus.is_dir():
        for p in corpus.iterdir():
            if p.is_dir() and TIER_NAME.match(p.name):
                by_name[p.name] = p
    if worlds is not None and worlds.is_dir():
        for p in worlds.iterdir():
            if p.is_dir() and TIER_NAME.match(p.name):
                label = p.name.removeprefix("tier")
                if label in CUT_OVER or p.name not in by_name:
                    by_name[p.name] = p
    unknown = sorted(wanted - set(by_name))
    if unknown:
        raise SystemExit(f"language_corpus: no corpus folder for {', '.join(unknown)}")
    return [by_name[name] for name in sorted(by_name, key=tier_key) if not wanted or name in wanted]


def load(root: Path):
    """The compiler's modules of the tree at `root`, taken from that tree first."""
    if str(root) not in sys.path:
        sys.path.insert(0, str(root))
    from simulation.language.frontend import errors
    from simulation.language import pipeline
    from simulation.language.analysis import run as engine_run
    return errors, pipeline, engine_run


def _span(error) -> str:
    span = error.primary
    return f"{span.file}:{span.line}:{span.first}-{span.last}"


def _failed(record: dict, error) -> None:
    record.update(code=error.code, span=_span(error), message=error.message)


class _Timeout(BaseException):
    """The alarm of the time limit. A BaseException, so the engine's own `except Exception` does not turn it into E901."""


def _alarm(signum, frame):
    raise _Timeout()


def program_record(path: Path, tier: str, modules, limit: float = 0) -> dict:
    """One program's record (the module's notes): check, lower, then run to the stop. With `limit` seconds, a program
    that has not finished by then has the code `timed out` and the run is stopped (a hang becomes a record, and the stall ends there)."""
    errors, pipeline, engine_run = modules
    name = f"{tier}/{path.name}"
    record = {"file": name, "tier": tier, "checked": False, "lowered": False, "ran": False,
              "code": None, "span": None, "message": "", "seconds": 0.0}
    started = time.perf_counter()
    previous = None
    if limit:
        previous = signal.signal(signal.SIGALRM, _alarm)
        signal.setitimer(signal.ITIMER_REAL, limit)
    try:
        text = path.read_text(encoding="utf-8")
        record["steps"] = steps_of(text)
        _record_stages(text, name, path.parent, record, pipeline, engine_run)
    except _Timeout:
        record.update(code=TIMEOUT, message=f"the program did not reach its stop within {limit:g} s; the run was stopped")
    except Exception as exc:  # the tool's own failure, reported as the compiler's E901 (E7)
        record.update(code="E901", span=f"{name}:1:1-1",
                      message=f"the tool failed on this program: {type(exc).__name__}: {exc}")
    finally:
        if limit:
            signal.setitimer(signal.ITIMER_REAL, 0)
            signal.signal(signal.SIGALRM, previous)
    record["seconds"] = round(time.perf_counter() - started, 3)
    return record


def steps_of(text: str):
    """The program's step count, its stop time over its step (both in seconds, as the program writes them), or None
    where the program has no `step` line or no `stop at` line (a `stop when` stops at an event, which has no time). An integer
    where the quotient is one to within rounding, else the quotient."""
    step = STEP.search(text)
    stop = STOP.search(text)
    if step is None or stop is None:
        return None
    count = float(stop.group(1)) * UNITS[stop.group(2)] / (float(step.group(1)) * UNITS[step.group(2)])
    nearest = round(count)
    return nearest if abs(count - nearest) <= 1e-9 * max(1.0, abs(count)) else count


def _record_stages(text, name, folder, record, pipeline, engine_run) -> None:
    """The three stages of a record, each stopping at its first error: check, lower, run."""
    checked = pipeline.check(text, file=name, folder=folder)
    if checked.errors:
        _failed(record, checked.errors[0])
        return
    record["checked"] = True
    if checked.form is None:
        record.update(code=WAITING, message=checked.lowering)
        return
    record["lowered"] = True
    result = engine_run.run(checked.form)
    if result.errors:
        _failed(record, result.errors[0])
    elif result.stopped:
        record["ran"] = True
    else:
        record.update(code=UNSTOPPED, message=f"the run did not reach its stop: {result.stop}")


def records(root: Path, tiers=(), progress=None, limit: float = LIMIT) -> list:
    """The records of every program of the corpus under `root` (or of the tiers given), in tier order."""
    modules = load(root)
    out = []
    for folder in corpus_folders(root / "tests" / "language" / "corpus", tiers, worlds=root / "worlds"):
        for path in sorted(folder.glob("*.scene")):
            record = program_record(path, folder.name, modules, limit)
            out.append(record)
            if progress is not None:
                status = "ran" if record["ran"] else (record["code"] or "checked")
                print(f"{status:12s} {record['seconds']:8.3f}s {record['file']}", file=progress, flush=True)
    return out


def head_commit(ref: str = "HEAD") -> str:
    return subprocess.run(["git", "rev-parse", ref], cwd=ROOT, capture_output=True, text=True,
                          check=True).stdout.strip()


def base_records(ref: str) -> Path:
    """The records of the commit REF names, made once and read by later callers (the module's notes)."""
    sha = head_commit(ref)
    CACHE.mkdir(parents=True, exist_ok=True)
    target = CACHE / f"{sha}.json"
    with open(CACHE / f"{sha}.lock", "w") as lock:
        fcntl.flock(lock, fcntl.LOCK_EX)  # a second caller waits for the first one's records
        if not target.exists():
            with tempfile.TemporaryDirectory() as tree:
                archive = subprocess.Popen(["git", "archive", sha], cwd=ROOT, stdout=subprocess.PIPE)
                subprocess.run(["tar", "-x", "-C", tree], stdin=archive.stdout, check=True)
                archive.wait()
                partial = CACHE / f"{sha}.partial.json"
                code = subprocess.call([PYTHON, str(ROOT / "tools" / "queue_run.py"), "--", PYTHON,
                                        str(Path(__file__).resolve()), "records", "--root", tree,
                                        "--commit", sha, "--out", str(partial)], cwd=tree)
                if code != 0 or not partial.exists():
                    sys.exit(f"language_corpus: the records of {sha} failed (exit {code})")
                partial.rename(target)
    return target


def _outcome(record: dict) -> tuple:
    return tuple(record[key] for key in OUTCOME_KEYS)


def _codes(rows: list) -> str:
    counts = Counter(r["code"] for r in rows if not r["ran"])
    if not counts:
        return "none"
    return ", ".join(f"{code} {n}" for code, n in sorted(counts.items(), key=lambda kv: (-kv[1], kv[0])))


def page_text(data: dict, base: dict | None = None) -> str:
    """The page: one row a tier in tier order, then the total, then the programs that timed out with their step counts.
    `base` is the base commit's records file as read (its programs give the moved column)."""
    rows = data["programs"]
    base_by_file = {r["file"]: r for r in base["programs"]} if base else None
    commit = (data.get("commit") or "unknown")[:12]
    columns = ["Tier", "Programs", "Checked", "Lowered", "Ran", "Timed out", "Failed", "Failed by code"]
    rule = ["---", "---:", "---:", "---:", "---:", "---:", "---:", "---"]
    if base_by_file is not None:
        columns.append("Moved vs base")
        rule.append("---:")
    lines = [
        "# The corpus run (Q7)",
        "",
        f"Generated by `python tools/language/language_corpus.py page` from the records of commit `{commit}`: every program of "
        "`worlds/tier*/` and `tests/language/corpus/`, run through `simulation/language` (check, lower, run to the stop).",
        "",
        "Each program counts once. Checked: no error in its parse, expansion or checks. Lowered: its form is made. Ran: "
        "the run reached its stop. Timed out: the program did not reach its stop within the time limit, and the run was "
        "stopped there. A program the compiler does not lower yet counts under `waiting`, the compiler's own word for a "
        "construct it does not lower yet; a failure names the code of its first error.",
        "",
        "| " + " | ".join(columns) + " |",
        "| " + " | ".join(rule) + " |",
    ]

    def cells(name: str, group: list) -> list:
        out = [name, str(len(group)), str(sum(r["checked"] for r in group)),
               str(sum(r["lowered"] for r in group)), str(sum(r["ran"] for r in group)),
               str(sum(r["code"] == TIMED_OUT for r in group)), str(sum(not r["ran"] for r in group)),
               _codes(group)]
        if base_by_file is not None:
            out.append(str(sum(1 for r in group if r["file"] not in base_by_file
                               or _outcome(base_by_file[r["file"]]) != _outcome(r))))
        return out

    tiers: dict = {}
    for row in rows:
        tiers.setdefault(row["tier"], []).append(row)
    for tier, group in tiers.items():
        lines.append("| " + " | ".join(cells(tier, group)) + " |")
    total = cells("Total", rows)
    lines.append("| " + " | ".join(total) + " |")
    if base_by_file is not None:
        base_commit = (base.get("commit") or "unknown")[:12]
        lines += ["", f"Moved vs base: a program counts when its checked, lowered, ran or code differs from its record "
                      f"at commit `{base_commit}`, or it has no record there."]
    timed = [r for r in rows if r["code"] == TIMED_OUT]
    lines += ["", "## Timed out", ""]
    if not timed:
        lines.append("None: every program reached its stop, or failed with an error, within the time limit.")
    else:
        lines += ["| Program | Seconds | Steps (stop over step) |", "|---|---:|---:|"]
        for r in timed:
            steps = "not stated" if r.get("steps") is None else f"{r['steps']:g}"
            lines.append(f"| {r['file']} | {r['seconds']:g} | {steps} |")
    return "\n".join(lines) + "\n"


def _write_json(data, out) -> None:
    text = json.dumps(data, indent=1, ensure_ascii=False) + "\n"
    if out is None:
        sys.stdout.write(text)
    else:
        Path(out).write_text(text, encoding="utf-8")


def main(argv=None) -> int:
    parser = argparse.ArgumentParser(prog="language_corpus.py", description="The corpus run of Q7 (sprint B36).")
    sub = parser.add_subparsers(dest="command", required=True)
    rec = sub.add_parser("records", help="run the corpus and write its records (JSON)")
    rec.add_argument("--tier", action="append", default=[], metavar="T", help="a tier to run (repeatable)")
    rec.add_argument("--root", default=str(ROOT), help="the tree to read: its tests/ and simulation/")
    rec.add_argument("--commit", default=None, help="the commit the records are of (default: HEAD of this tree)")
    rec.add_argument("--out", default=None, help="the file to write (default: stdout)")
    rec.add_argument("--limit", type=float, default=LIMIT, help="seconds a program may take (default: %(default)s)")
    base = sub.add_parser("base", help="print the path of the records of a commit, made once")
    base.add_argument("ref", nargs="?", default="origin/language/next")
    pg = sub.add_parser("page", help="write docs/lab/language_corpus.md from a records file")
    pg.add_argument("records")
    pg.add_argument("--base", default=None, help="the base commit's records file, for the moved column")
    pg.add_argument("--out", default=str(PAGE))
    args = parser.parse_args(argv)

    if args.command == "records":
        root = Path(args.root).resolve()
        commit = args.commit or (head_commit() if root == ROOT else None)
        programs = records(root, args.tier, progress=sys.stderr, limit=args.limit)
        _write_json({"commit": commit, "programs": programs}, args.out)
        return 0
    if args.command == "base":
        print(base_records(args.ref))
        return 0
    data = json.loads(Path(args.records).read_text(encoding="utf-8"))
    base_data = json.loads(Path(args.base).read_text(encoding="utf-8")) if args.base else None
    Path(args.out).write_text(page_text(data, base_data), encoding="utf-8")
    print(args.out)
    return 0


if __name__ == "__main__":
    sys.exit(main())
