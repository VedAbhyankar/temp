"""`lint FILE ...` reports what is legal but looks wrong: a line not in canonical form, a setting left to the Scene's
default, a let, param or watch that no line reads. A program with an error prints its errors. Exit status: 0 when
nothing but defaults is found; 1 for an error, a format finding or an unused finding.
"""

from __future__ import annotations

import argparse
from pathlib import Path

from scene_tools import show
from simulation.language import pipeline
from simulation.language.frontend.table import columns


def run(argv) -> int:
    parser = argparse.ArgumentParser(prog="world.py lint", description="Report what is legal but looks wrong.")
    parser.add_argument("files", nargs="+", metavar="FILE")
    args = parser.parse_intermixed_args(argv)
    status = 0
    rows = []
    for name in args.files:
        path = Path(name)
        text = path.read_text(encoding="utf-8")
        checked = pipeline.check(text, file=name, folder=path.parent)
        if checked.errors:
            print("\n".join(show.error_lines(checked.errors, checked.sources, name)))
            status = 1
            continue
        for finding in pipeline.lint(text, file=name, folder=path.parent):
            rows.append((f"{name}:{finding.line}" if finding.line else name, finding.kind, finding.text))
            if finding.kind != "default":
                status = 1
    if rows:
        print("\n".join(columns(("where", "kind", "finding"), rows)))
    return status
