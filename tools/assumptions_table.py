"""Write docs/ASSUMPTIONS.md's table of every assumption, from the registries.

    python tools/assumptions_table.py          write the table
    python tools/assumptions_table.py --check  say whether the table is current

Each row gives an assumption's id, tier, layer and title, read from
simulation.readings.assumptions_held(), in the registries' order. The former id, from
before the renaming of 2026-10-06, is kept from the table as it stands. An assumption
made since has none ("-").
"""

import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))

from simulation.readings import assumptions_held  # noqa: E402

DOC = ROOT / "docs" / "ASSUMPTIONS.md"
HEADER = "| Id | Tier | Layer | Title | Former id |\n|---|---|---|---|---|\n"


def _key(entry):
    """An entry's place in the table: its tier (a letter after it sorts within the tier, as 14a
    before 14b), then its number."""
    tier, number = entry["id"][1:].split(".")
    digits = re.match(r"(\d+)([a-z]?)$", tier)
    return int(digits.group(1)), digits.group(2), int(number)


def table(text):
    """The table, each row's former id read from `text`, the document as it stands."""
    former = dict(re.findall(r"^\| (A\d+\.\d+) \|[^\n]*\| ([^|\n]+) \|$", text, re.MULTILINE))
    rows = []
    for entry in sorted(assumptions_held(), key=_key):
        old = former.get(entry["id"], "-").strip()
        rows.append(
            f"| {entry['id']} | {entry['tier']} | {entry['layer']} | {entry['title']} | {old} |\n"
        )
    return HEADER + "".join(rows)


def rewritten(text):
    """`text` with its table replaced by the current one."""
    start = text.index(HEADER)
    end = start + len(HEADER)
    lines = text[end:].split("\n")
    rest = 0
    while rest < len(lines) and lines[rest].startswith("| A"):
        rest += 1
    return text[:start] + table(text) + "\n".join(lines[rest:])


def main():
    """Write the table, or with --check say whether it is current; the exit code."""
    text = DOC.read_text(encoding="utf-8")
    new = rewritten(text)
    if "--check" in sys.argv:
        print(f"{DOC.relative_to(ROOT)} is {'up to date' if new == text else 'stale'}")
        return 0 if new == text else 1
    DOC.write_text(new, encoding="utf-8")
    print(f"wrote {DOC.relative_to(ROOT)}: {new.count(chr(10) + '| A')} assumptions")
    return 0


if __name__ == "__main__":
    sys.exit(main())
