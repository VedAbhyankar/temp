"""Write docs/notes/assumptions/tier<N>.md, one file per tier, and the index in docs/notes/ASSUMPTIONS.md, from the registries.

    python tools/assumptions_table.py          write the files
    python tools/assumptions_table.py --check  say whether every file and the index are current; the exit code

The rows are read from simulation.readings.assumptions_held(), which discovers every registry by package
(simulation/epistemic/registry.py, owner item 111): a new tier adds its own registry module and this writes its own file.
Each row gives an assumption's id, tier, layer and title, in the order of the id: a tier's sub-tiers (13a, 13b) follow
one another. The former id, from before the renaming of 2026-10-06, is kept from the file as it stands; an assumption
made since has none ("-").
"""

import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))

from simulation.observables.readings import assumptions_held  # noqa: E402

DOC = ROOT / "docs" / "notes" / "ASSUMPTIONS.md"
DIR = ROOT / "docs" / "notes" / "assumptions"
HEADER = "| Id | Tier | Layer | Title | Former id |\n|---|---|---|---|---|\n"
INDEX_START = "<!-- tier-index:start -->"
INDEX_END = "<!-- tier-index:end -->"
ROW = re.compile(r"^\| (A[\w.]+) \|[^\n]*\| ([^|\n]+) \|$", re.MULTILINE)


def _key(entry):
    """An entry's place in its tier's file: its sub-tier's letter (13a), then its numbers, so A13a.0.1 follows A13.29
    and precedes A13b's."""
    major, _, numbers = entry["id"][1:].partition(".")
    found = re.fullmatch(r"(\d+)([a-z]?)", major)
    return int(found.group(1)), found.group(2), tuple(int(n) for n in numbers.split("."))


def _tier_number(entry):
    """The tier an entry belongs to: 11 for 11c, 13 for 13b."""
    return int(re.match(r"\d+", str(entry["tier"])).group(0))


def former_ids():
    """Each id's former id, read from the files as they stand and from the old table in ASSUMPTIONS.md if it has one."""
    texts = [DOC.read_text(encoding="utf-8")] if DOC.exists() else []
    if DIR.exists():
        texts += [path.read_text(encoding="utf-8") for path in sorted(DIR.glob("tier*.md"))]
    former = {}
    for text in texts:
        for ident, old in ROW.findall(text):
            former.setdefault(ident, old.strip())
    return former


def tier_file(number, entries, former):
    """The file of one tier: its title, and its rows in the order of their ids."""
    rows = "".join(
        f"| {e['id']} | {e['tier']} | {e['layer']} | {e['title']} | {former.get(e['id'], '-')} |\n"
        for e in sorted(entries, key=_key)
    )
    return (
        f"# Assumptions of Tier {number}\n\n"
        "The assumptions the registries hold for this tier, engine and simulation, written by "
        "`tools/assumptions_table.py` from the registries (`simulation/epistemic/registry.py`). Do not edit by hand.\n\n"
        + HEADER
        + rows
    )


def groups():
    """Tier number -> its entries, every registry's entries among them."""
    out = {}
    for entry in assumptions_held():
        out.setdefault(_tier_number(entry), []).append(entry)
    return dict(sorted(out.items()))


def index(grouped):
    """The index of tiers, between its markers, in docs/notes/ASSUMPTIONS.md."""
    rows = []
    for number, entries in grouped.items():
        engine = sum(1 for e in entries if e["layer"] == "engine")
        simulation = len(entries) - engine
        rows.append(
            f"| [Tier {number}](assumptions/tier{number}.md) | {len(entries)} | {engine} | {simulation} |\n"
        )
    return (
        f"{INDEX_START}\n"
        "| Tier | Assumptions | Engine | Simulation |\n|---|---|---|---|\n"
        + "".join(rows)
        + f"{INDEX_END}"
    )


def rewritten_doc(text, grouped):
    """`text` with its index between the markers replaced by the current index, and any old table dropped."""
    head, _, _ = text.partition("## Every assumption")
    if not head:
        head = text
    if INDEX_START in head:
        before, _, rest = head.partition(INDEX_START)
        _, _, after = rest.partition(INDEX_END)
        head = before + index(grouped) + after
    else:
        head = head.rstrip("\n") + "\n\n## The tiers\n\n" + index(grouped) + "\n"
    return head


def expected(grouped, former):
    """Every tier file's expected text, by path."""
    return {DIR / f"tier{number}.md": tier_file(number, entries, former) for number, entries in grouped.items()}


def main():
    """Write the files, or with --check say whether they are current; the exit code."""
    grouped = groups()
    former = former_ids()
    files = expected(grouped, former)
    current_doc = DOC.read_text(encoding="utf-8") if DOC.exists() else ""
    new_doc = rewritten_doc(current_doc, grouped)
    stale = []
    for path, text in files.items():
        if not path.exists() or path.read_text(encoding="utf-8") != text:
            stale.append(path)
    if new_doc != current_doc:
        stale.append(DOC)
    if "--check" in sys.argv:
        for path in stale:
            print(f"{path.relative_to(ROOT)} is stale")
        print("assumption tables: " + ("up to date" if not stale else f"{len(stale)} stale"))
        return 0 if not stale else 1
    DIR.mkdir(parents=True, exist_ok=True)
    for path, text in files.items():
        path.write_text(text, encoding="utf-8")
    DOC.write_text(new_doc, encoding="utf-8")
    total = sum(len(v) for v in grouped.values())
    print(f"wrote {len(files)} tier files and {DOC.relative_to(ROOT)}: {total} assumptions")
    return 0


if __name__ == "__main__":
    sys.exit(main())
