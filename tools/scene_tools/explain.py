"""`explain FILE` (T4) and `explain CODE` (T5): a checked program read back in sentences, or an error code's page.

`explain FILE` prints each line's sentence, opened by its number; then the defaults the program leaves to the language,
the questions the run is asked, and the tier the program stands on. A program with an error is not explained: its errors
are printed as `check` prints them, and the exit status is 1. `explain CODE` (a code of section 4.4, such as E412) prints
the code's rule, its message and help, and its golden case: the refused program with its output as `check` prints it.
The exit status is 0 when the explanation or the page is printed, 1 where the program holds an error, and 2 where the
compiler cannot explain it (E901, a program that does not lower yet) or the code is unknown.
"""

from __future__ import annotations

import argparse
import re
import sys
from pathlib import Path

from simulation.language_next import errors, explain as E

ROOT = Path(__file__).resolve().parents[2]
GOLDEN = ROOT / "tests" / "language" / "golden"
CODE = re.compile(r"^E[0-9]{3}$")


def run(argv) -> int:
    parser = argparse.ArgumentParser(prog="world_next.py explain",
                                     description="Read a program back in sentences (T4), or print a code's page (T5).")
    parser.add_argument("target", metavar="FILE|CODE")
    args = parser.parse_intermixed_args(argv)
    if CODE.match(args.target):
        return _code_page(args.target)
    return _program(args.target)


def _program(name: str) -> int:
    path = Path(name)
    if not path.exists():
        print(f"explain: {name}: no such file.", file=sys.stderr)
        return 2
    text = path.read_text(encoding="utf-8")
    explanation, checked = E.explain(text, file=name, folder=path.parent)
    if checked.compiler_failed:
        print(errors.format_report(checked.errors, checked.sources))
        return 2
    if checked.errors:
        print(errors.format_report(checked.errors, checked.sources))
        print(f"{name}: {len(checked.errors)} errors.")
        return 1
    if explanation is None:
        print(f"explain: {name}: {checked.lowering}.", file=sys.stderr)
        return 2
    print(f"{path.name}, written in language 1.")
    for line in explanation.lines:
        print(f"  line {line.number:<3} {line.sentence}")
    if explanation.defaults:
        print("Left to the language:")
        for sentence in explanation.defaults:
            print(f"  {sentence}.")
    for sentence in explanation.questions:
        print(sentence)
    print(explanation.tier)
    return 0


def _code_page(code: str) -> int:
    entry = errors.CODES.get(code)
    if entry is None:
        print(f"explain: {code}: no such error code (section 4.4).", file=sys.stderr)
        return 2
    print(f"{code}, {entry['phase']}, rule {entry['rule']}.")
    print(f"  message: {entry['message']}")
    print(f"  help: {entry['help']}")
    golden = sorted(GOLDEN.glob(f"{code}*.scene"))
    for scene in golden:
        print(f"Refused, {scene.name}:")
        for line in scene.read_text(encoding="utf-8").splitlines():
            print(f"  {line}")
        output = scene.with_suffix(".out")
        if output.exists():
            print("It prints:")
            for line in output.read_text(encoding="utf-8").splitlines():
                print(f"  {line}")
    return 0
