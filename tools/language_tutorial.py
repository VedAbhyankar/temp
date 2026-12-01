"""The scene language's tutorial: its programs run, and the output the chapters quote comes from the runs.

    python tools/language_tutorial.py refresh [CHAPTER ...]   rewrite each chapter's quoted programs and outputs
    python tools/language_tutorial.py check [CHAPTER ...]     list every quotation that differs from its run, exit 1 if any
    python tools/language_tutorial.py find FILE               the search of the program's `find` statement (W10)
    python tools/language_tutorial.py sweep FILE              every member of the program's sweeps, run and answered (W1)

A chapter (`docs/language/tutorial/NN_name.md`) holds two kinds of block, each opened by a comment line:

    <!-- include: 01_first_drop.scene -->      the next fenced block is that program, from tests/language/tutorial/
    <!-- run: check 01_first_drop.scene -->    the next fenced block is the command and its output

A `run` comment names a command of tools/world_next.py (check, run, explain, ask, bends, fmt) or of this tool (find,
sweep) and its arguments, split as a shell splits them. `ask FILE --each | E1 ; E2` feeds the expressions E1 and E2 on
the standard input, one a line; a trailing `::first N` keeps the first N lines of the output. A comment `<!-- waits: BRANCH -->` before either marks a block whose program needs a
branch not yet merged; `check` lists such a block as waiting and does not run it.

`find` and `sweep` are answered by this tool in the tutorial's own form; tools/world_next.py also has `find`, and runs a
sweep as a table with `run`. Standard library and simulation/language_next only; run from the repository's root.
"""

from __future__ import annotations

import re
import shlex
import subprocess
import sys
from concurrent.futures import ThreadPoolExecutor
from dataclasses import dataclass
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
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
    """The argument of a `run` marker as (the shown command, the argv, the standard input): `ask FILE --each | A ; B`
    reads A and B, one a line, from the standard input."""
    stdin = None
    argument = argument.split(" ::first ")[0]
    if " | " in argument:
        argument, expressions = argument.split(" | ", 1)
        stdin = "\n".join(part.strip() for part in expressions.split(";")) + "\n"
    words = shlex.split(argument)
    verb, rest = words[0], words[1:]
    rest = [f"tests/language/tutorial/{w}" if w.endswith(".scene") else w for w in rest]
    tool = "tools/language_tutorial.py" if verb in ("find", "sweep") else "tools/world_next.py"
    shown = "python " + tool + " " + " ".join(shlex.quote(w) if " " in w else w for w in [verb, *rest])
    if stdin is not None:
        shown = "printf '" + stdin.replace("\n", "\\n") + "' | " + shown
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


def verb_of(name: str) -> str:
    """The command that runs a program: `sweep` or `find` where it holds that statement, else `run`."""
    text = program_text(name)
    for verb in ("sweep", "find"):
        if "_error_" not in name and any(line.startswith(verb + " ") for line in text.split("\n")):
            return verb
    return "run"


def status_of(name: str):
    """(exit status, output) of a program's command; the status is 1 for a program that holds an error."""
    argv = [sys.executable, str(ROOT / ("tools/language_tutorial.py" if verb_of(name) != "run" else "tools/world_next.py")),
            verb_of(name), f"tests/language/tutorial/{name}"]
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


# find and sweep -----------------------------------------------------------------------------------------------

def find_command(argv) -> int:
    from simulation.language_next import search
    path = Path(argv[0])
    try:
        found = search.find(path.read_text(encoding="utf-8"), file=argv[0], folder=path.parent)
    except search.SearchError as refusal:
        from simulation.language_next import errors
        print(f"find: {refusal}")
        for error in refusal.errors:
            print(errors.format_error(error, {argv[0]: tuple(path.read_text(encoding="utf-8").split("\n"))}))
        return 1
    lines = search.report_lines(found)
    if "--record" in argv:
        shown = lines
    else:  # the header, the cells that meet the goal and the cells still open; the others are counted
        shown = lines[:1] + [line for line, cell in zip(lines[1:], found.cells)
                             if cell.status in (search.MEETS, search.OPEN)]
        counts = {}
        for cell in found.cells:
            counts[cell.status] = counts.get(cell.status, 0) + 1
        shown.append("cells by status: " + ", ".join(f"{n} {status}" for status, n in sorted(counts.items())) + ".")
    for line in shown:
        print(line)
    return 0


def sweep_command(argv) -> int:
    from simulation.language_next import answers, errors, lower, tables
    from simulation.language_next import run as runner
    from scene_tools import run as tools_run
    path = Path(argv[0])
    text = path.read_text(encoding="utf-8")
    sources = {argv[0]: tuple(text.split("\n"))}
    found = list(lower.diagnose(text, file=argv[0], table=tables.load_constructs(), folder=path.parent, root=ROOT))
    if found:
        print(errors.format_report(sorted(found, key=errors.sort_key), sources))
        return 1
    members = lower.lower_family(text, file=argv[0], folder=path.parent, root=ROOT)
    print(f"{path.name}: {len(members)} members.")
    for key, form in members:
        result = runner.run(form)
        print(f"{key}: run to {result.stop}.")
        for line in tools_run.watch_lines(result, form):
            print(line)
        for line in tools_run.answer_lines(answers.answer_questions(result, form), sources):
            print(line)
    return 0


def main(argv) -> int:
    if not argv:
        print(__doc__)
        return 2
    verb, rest = argv[0], argv[1:]
    sys.path.insert(0, str(ROOT / "tools"))
    if verb == "find":
        return find_command(rest)
    if verb == "sweep":
        return sweep_command(rest)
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
