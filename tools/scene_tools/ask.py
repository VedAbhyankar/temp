"""`ask FILE EXPR` (T8): runs the program once and prints the answer to one expression of the grammar of `ask` (section 2.3).

The expression is typed against the program's own names by the checker: it is read as an `ask` line appended to the
program's text, so a name the program does not declare is an error at the appended line, as in the program.
`ask FILE --each` reads the expressions one a line from the standard input, to its end, and answers them all on that one
run, in order; a blank line and a line beginning with `#` are skipped.
Exit status: 0 when every answer is given, 1 where the program or an expression holds an error (E802 included), 2 where
the compiler fails or the command line is malformed.
"""

from __future__ import annotations

import argparse
import sys
from pathlib import Path

from scene_tools import run as runner


def run(argv) -> int:
    parser = argparse.ArgumentParser(prog="world_next.py ask", description="Answer expressions on one run (T8).")
    parser.add_argument("file", metavar="FILE")
    parser.add_argument("expression", nargs="?", metavar="EXPR", help="the expression, as an ask line writes it")
    parser.add_argument("--each", action="store_true", help="read the expressions one a line from the standard input")
    args = parser.parse_intermixed_args(argv)
    if args.each == (args.expression is not None):
        print("ask: give one EXPR, or --each with the expressions on the standard input.", file=sys.stderr)
        return 2
    path = Path(args.file)
    if not path.exists():
        print(f"ask: {args.file}: no such file.", file=sys.stderr)
        return 2
    expressions = _expressions(sys.stdin.read()) if args.each else [args.expression]
    base = path.read_text(encoding="utf-8").rstrip("\n") + "\n"
    text = base + "".join(f"ask {expression}\n" for expression in expressions)
    outcome = runner.execute(text, file=args.file, folder=path.parent)
    if outcome.text:
        print(outcome.text)
        return outcome.status
    if outcome.family is not None:  # a sweep: each member's answers, the asked expressions the last columns
        print(runner.family_table(outcome.family, outcome.sources))
        return outcome.status
    mine = outcome.answered[-len(expressions):]
    for answer, expression in zip(mine, expressions):
        answer.name = answer.name or expression  # an unlabelled expression answers under its own text
    for line in runner.answer_lines(mine, outcome.sources):
        print(line)
    return outcome.status


def _expressions(text: str) -> list:
    return [line.strip() for line in text.splitlines() if line.strip() and not line.strip().startswith("#")]
