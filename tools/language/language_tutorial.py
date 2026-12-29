"""The scene language's tutorial: its programs run, and the output the chapters quote comes from the runs.

    python tools/language/language_tutorial.py refresh [CHAPTER ...]   rewrite each chapter's quoted programs and outputs
    python tools/language/language_tutorial.py check [CHAPTER ...]     list every quotation that differs from its run, exit 1 if any

A chapter (`docs/language/tutorial/NN_name.md`) holds two kinds of block, each opened by a comment line:

    <!-- include: 01_first_drop.scene -->        the next fenced block is that program, from tests/language/tutorial/
    <!-- run: stage check 01_first_drop.scene --> the next fenced block is the command and its output

A `run` comment names a command of tools/world.py and its arguments, split as a shell splits them. A trailing
`::first N` keeps the first N lines of the output. Standard library only; run from the repository's root.
"""

from __future__ import annotations

import re
import shlex
import subprocess
import sys
from concurrent.futures import ThreadPoolExecutor
from dataclasses import dataclass
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT))

CHAPTERS = ROOT / "docs" / "language" / "tutorial"
PROGRAMS = ROOT / "tests" / "language" / "tutorial"
TIMEOUT = 280
FENCE = "```"
MARK = re.compile(r"^<!-- (include|run|waits): (.*) -->$")


@dataclass(frozen=True)
class Block:
    """A quotation in a chapter: its kind ('include' or 'run'), its argument, the branch it waits on, and its lines
    (first, last) in the chapter's text, counted from 0, the fenced block's own lines included."""

    kind: str
    argument: str
    waits: str
    first: int
    last: int


def blocks(lines) -> list:
    """The quotations of a chapter, in order: each marker comment followed by its fenced block."""
    found, waits, index = [], "", 0
    while index < len(lines):
        match = MARK.match(lines[index])
        if match is None:
            index += 1
            continue
        kind, argument = match.groups()
        if kind == "waits":
            waits = argument
            index += 1
            continue
        start = index + 1
        if start >= len(lines) or not lines[start].startswith(FENCE):
            raise ValueError(f"line {index + 1}: a marker is followed by a fenced block")
        end = start + 1
        while not lines[end].startswith(FENCE):
            end += 1
        found.append(Block(kind, argument, waits, start, end))
        waits, index = "", end + 1
    return found


def program_text(name: str) -> str:
    return (PROGRAMS / name).read_text(encoding="utf-8").rstrip("\n")


def command_of(argument: str):
    """The argument of a `run` marker as (the shown command, the argv, the standard input)."""
    stdin = None
    argument = argument.split(" ::first ")[0]
    words = shlex.split(argument)
    verb, rest = words[0], words[1:]
    rest = [f"tests/language/tutorial/{w}" if w.endswith(".scene") else w for w in rest]
    tool = "tools/world.py"
    shown = "python " + tool + " " + " ".join(shlex.quote(w) if " " in w else w for w in [verb, *rest])
    return shown, [sys.executable, str(ROOT / tool), verb, *rest], stdin


_cache: dict = {}


def execute(argument: str) -> str:
    """The text a `run` marker's command prints, standard output then standard error (a run's own words). A marker
    ending `::first N` quotes the first N lines of the output alone."""
    if argument not in _cache:
        shown, argv, stdin = command_of(argument)
        first = int(argument.split(" ::first ")[1]) if " ::first " in argument else None
        try:
            done = subprocess.run(argv, input=stdin, capture_output=True, text=True, cwd=ROOT, timeout=TIMEOUT)
            out = (done.stdout + done.stderr).rstrip("\n")
            if first is not None:
                out = "\n".join(out.split("\n")[:first])
        except subprocess.TimeoutExpired:
            out = f"timed out after {TIMEOUT} s"
        _cache[argument] = f"$ {shown}\n{out}" if out else f"$ {shown}"
    return _cache[argument]


def wanted(block: Block) -> str:
    """The text the block should hold: the program's file, or the command with its output."""
    if block.kind == "include":
        return program_text(block.argument)
    return execute(block.argument)


def current(lines, block: Block) -> str:
    return "\n".join(lines[block.first + 1:block.last])


def programs() -> list:
    """Every program of the tutorial, by file name."""
    return sorted(p.name for p in PROGRAMS.glob("*.scene"))


def status_of(name: str):
    """(exit status, output) of a program's command; the status is 1 for a program that holds an error."""
    argv = [sys.executable, str(ROOT / "tools/world.py"), "run", f"tests/language/tutorial/{name}"]
    try:
        done = subprocess.run(argv, capture_output=True, text=True, cwd=ROOT, timeout=TIMEOUT)
        return done.returncode, done.stdout + done.stderr
    except subprocess.TimeoutExpired:
        return 124, f"timed out after {TIMEOUT} s"


def status_all(names) -> dict:
    with ThreadPoolExecutor(6) as pool:
        return dict(zip(names, pool.map(status_of, names)))


def included(name: str) -> bool:
    """Whether some chapter quotes the program."""
    return any(f"<!-- include: {name} -->" in p.read_text(encoding="utf-8") for p in chapter_files(()))


def run_all(items) -> None:
    """Run the commands of the quotations that do not wait, in parallel (each command is a process)."""
    arguments = sorted({b.argument for b in items if b.kind == "run" and not b.waits})
    with ThreadPoolExecutor(6) as pool:
        list(pool.map(execute, arguments))


def refresh(path: Path) -> int:
    lines = path.read_text(encoding="utf-8").split("\n")
    found = blocks(lines)
    run_all(found)
    for block in reversed(found):
        if block.waits:
            continue
        lines[block.first + 1:block.last] = wanted(block).split("\n")
    path.write_text("\n".join(lines), encoding="utf-8")
    return sum(1 for b in found if not b.waits)


def differences(path: Path) -> list:
    """(chapter, line, kind, argument, why) for each quotation that differs from its run; a waiting one is reported with
    the branch it waits on and is not run."""
    lines = path.read_text(encoding="utf-8").split("\n")
    found = blocks(lines)
    run_all(found)
    out = []
    for block in found:
        if block.waits:
            out.append((path.name, block.first, block.kind, block.argument, f"waits on {block.waits}"))
        elif current(lines, block) != wanted(block):
            out.append((path.name, block.first, block.kind, block.argument, "differs from its run"))
    return out


def chapter_files(names) -> list:
    if names:
        return [CHAPTERS / (n if n.endswith(".md") else n + ".md") for n in names]
    return sorted(p for p in CHAPTERS.glob("[0-9][0-9]_*.md"))


def main(argv) -> int:
    if not argv:
        print(__doc__)
        return 2
    verb, rest = argv[0], argv[1:]
    sys.path.insert(0, str(ROOT / "tools"))
    if verb == "refresh":
        for path in chapter_files(rest):
            print(f"{path.name}: {refresh(path)} quotations refreshed.")
        return 0
    if verb == "check":
        bad = [d for path in chapter_files(rest) for d in differences(path)]
        for name, line, kind, argument, why in bad:
            print(f"{name}:{line + 1}: {kind} {argument}: {why}")
        return 1 if any(d[4] == "differs from its run" for d in bad) else 0
    print(f"language_tutorial: no command {verb}.", file=sys.stderr)
    return 2


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
