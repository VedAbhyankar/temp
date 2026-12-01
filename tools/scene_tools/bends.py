"""`bends [ID]` (T6): the assumptions a scene may bend, read from simulation.universe.BENDS (each tier's bends, registered by
register_bend), in the order of the ladder. Without an ID, one line an assumption; with an ID, its page: the tier and
title, the value in our universe, the values a bend may take, the form its bend is written in (E504), its meaning, and
the programs that bend it. The programs are read from worlds/ and from tests/language/corpus (the migrated programs,
M2): a bend line names the id. An unknown ID is a malformed command line, exit 2, and the message names this list.
"""

from __future__ import annotations

import argparse
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
PROGRAM_ROOTS = ("worlds", "tests/language/corpus")
FORMS = {
    "range": "bend {id} L to U",
    "switch": "bend {id} on|off",
    "choice": "bend {id} WORD",
    "number": "bend {id} N",
    "per axis": "bend {id} N",
}


def registry() -> dict:
    """The registry of bends, filled by importing simulation.presets (the import is the registration)."""
    from simulation import presets  # noqa: F401  (the import registers each tier's bends)
    from simulation import universe

    return universe.BENDS


def _sentence(text: str) -> str:
    text = str(text).strip()
    return text if text.endswith(".") else text + "."


def bent_by(assumption_id: str, root: Path = ROOT) -> list:
    """The programs (relative paths) with a `bend ID` line, in the program roots of the repository."""
    pattern = re.compile(r"^\s*bend\s+" + re.escape(assumption_id) + r"(\s|$)", re.MULTILINE)
    found = []
    for folder in PROGRAM_ROOTS:
        for path in sorted((root / folder).rglob("*.scene")) if (root / folder).is_dir() else []:
            if pattern.search(path.read_text(encoding="utf-8")):
                found.append(path.relative_to(root).as_posix())
    return found


def page(bend, root: Path = ROOT) -> list:
    """The page of one assumption (T6)."""
    programs = bent_by(bend.assumption_id, root)
    lines = [f"{bend.assumption_id}, Tier {bend.tier}: {_sentence(bend.title).rstrip('.')}."]
    lines.append(f"  ours: {_sentence(bend.ours)}")
    lines.append(f"  a bend may take: {_sentence(bend.allowed)}")
    form = FORMS.get(bend.kind, "bend {id} VALUE").format(id=bend.assumption_id)
    if bend.choices:
        form += " (" + ", ".join(str(choice) for choice in bend.choices) + ")"
    lines.append(f"  written: {form} (E504).")
    lines.append(f"  meaning: {_sentence(bend.meaning)}")
    lines.append("  bent by: " + (", ".join(programs) if programs else "no program of the corpus") + ".")
    return lines


def listing(bends: dict) -> list:
    """One line an assumption: its id, tier, title and our value."""
    return [f"{key}  tier {bend.tier}  {bend.title}  (ours: {_sentence(bend.ours).rstrip('.')})"
            for key, bend in bends.items()]


def run(argv) -> int:
    parser = argparse.ArgumentParser(prog="world_next.py bends", description="The assumptions a scene may bend (T6).")
    parser.add_argument("id", nargs="?", metavar="ID", help="one assumption, such as A7.6, at length")
    args = parser.parse_intermixed_args(argv)
    bends = registry()
    if args.id is None:
        for line in listing(bends):
            print(line)
        print(f"{len(bends)} assumptions may be bent.")
        return 0
    bend = bends.get(args.id)
    if bend is None:
        print(f"bends: {args.id} is no assumption a scene may bend; run `world_next.py bends` for the list (E503).",
              file=sys.stderr)
        return 2
    for line in page(bend):
        print(line)
    return 0
