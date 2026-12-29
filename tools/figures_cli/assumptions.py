"""The assumptions' lint (docs/project/plans/assumptions.md, section 3).

    python3 tools/figures_cli/assumptions.py lint 0          the records of Tier 0 (also 1, 11a, or 0,1)

For each record of the tiers named, the lint checks:

- fields: every field of the plan is set and in its form (missing / form):
  title of 8 words or fewer; statement of 40 words or fewer; kind one of the six; limit stated
  unless the kind is convention or invariant; bend None (missing), NoBend(reason) with a reason,
  or the id of a bend registered in simulation/epistemic/universe.py for the same tier; lift held or
  liftable; shown_by a non-empty tuple of preset names; book a non-empty section name;
- enforced_by: each place is importable and resolves to an attribute (enforced), and the
  place's source cites the record's id (citation);
- cited: each id the code of the tier's modules cites (a module whose TIER is the tier, found by
  ast, in mathematics/, physics/, simulation/, viz/ and tools/) has a record (cited);
- bends: each bend in simulation/epistemic/universe.py of the tier has a record that names it (bend).

Each finding is one line, `<check> <id> <module>: <message>`, then a count. The exit status is 1
when the count is above zero (docs/project/plans/assumptions.md, section 5, sprint 1).
"""

import argparse
import ast
import importlib
import inspect
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT))

from physics.assumptions.tier0 import KINDS, KINDS_WITHOUT_LIMIT, LIFTS, NoBend  # noqa: E402
from simulation.epistemic import universe  # noqa: E402
from simulation.epistemic.registry import registries  # noqa: E402

TITLE_WORDS = 8
STATEMENT_WORDS = 40
AREAS = ("mathematics", "physics", "simulation", "viz", "tools")
ID_IN_TEXT = re.compile(r"(?<![A-Za-z0-9_.])A(\d+)\.(\d+)(?![0-9])")
ID_TOKEN = r"(?<![A-Za-z0-9_.]){}(?![0-9])"


def load_bends():
    """Import every module of simulation/ that registers a bend, so that universe.BENDS is complete."""
    for path in sorted((ROOT / "simulation").rglob("*.py")):
        text = path.read_text(encoding="utf-8")
        if "register_bend(" in text and "def register_bend" not in text:
            name = ".".join(path.relative_to(ROOT).with_suffix("").parts)
            importlib.import_module(name)


def tier_label(value):
    """A module's TIER as a label: 0, 11, or 11a for (11, "a")."""
    if isinstance(value, tuple):
        return f"{value[0]}{value[1]}"
    return str(value)


def tier_modules(tier):
    """The modules whose TIER declaration names the tier, as (relative path, source text)."""
    found = []
    for area in AREAS:
        for path in sorted((ROOT / area).rglob("*.py")):
            text = path.read_text(encoding="utf-8")
            try:
                tree = ast.parse(text)
            except SyntaxError:
                continue
            for node in tree.body:
                if not isinstance(node, ast.Assign):
                    continue
                if not any(isinstance(target, ast.Name) and target.id == "TIER" for target in node.targets):
                    continue
                try:
                    value = ast.literal_eval(node.value)
                except ValueError:
                    continue
                if tier_label(value) == tier:
                    found.append((path.relative_to(ROOT).as_posix(), text))
    return found


def resolve(place):
    """The object a dotted place names, or (None, reason)."""
    if "::" in place or "/" in place or place.endswith(".py"):
        return None, "a file path, and no importable place"
    parts = place.split(".")
    for cut in range(len(parts), 0, -1):
        try:
            obj = importlib.import_module(".".join(parts[:cut]))
        except Exception:  # not a module at this cut; try a shorter prefix
            continue
        for attribute in parts[cut:]:
            if not hasattr(obj, attribute):
                return None, f"no attribute {attribute!r}"
            obj = getattr(obj, attribute)
        return obj, ""
    return None, "no module of that name imports"


def cites(source, assumption_id):
    return re.search(ID_TOKEN.format(re.escape(assumption_id)), source) is not None


def lint(tiers):
    findings = []

    def find(check, assumption_id, module, message):
        findings.append(f"{check} {assumption_id} {module}: {message}")

    load_bends()
    records = []  # (record, module, tier label)
    for registry in registries():
        for record in registry.assumptions:
            records.append((record, registry.module, str(registry.tier)))
    ids = {record.id for record, _, _ in records}

    for tier in tiers:
        for record, module, record_tier in records:
            if record_tier != tier:
                continue
            check_fields(record, module, tier, find)
            check_enforcement(record, module, find)
        for relative, text in tier_modules(tier):
            for found in ID_IN_TEXT.finditer(text):
                cited = f"A{found.group(1)}.{found.group(2)}"
                if cited in ids:
                    continue
                line = text.count("\n", 0, found.start()) + 1
                find("cited", cited, f"{relative}:{line}", "the code cites an id with no record")
        bound = {record.bend for record, _, record_tier in records if record_tier == tier and isinstance(record.bend, str)}
        for bend_id, found_bend in universe.BENDS.items():
            if str(found_bend.tier) == tier and bend_id not in bound:
                find("bend", bend_id, "simulation/epistemic/universe.py", f"no record names the bend {found_bend.title!r}")
    return findings


def check_fields(record, module, tier, find):
    """Each plan field is set and in its form (sections 1 and 2 of the plan)."""
    title_words = len(record.title.split()) if isinstance(record.title, str) else 0
    if title_words == 0:
        find("missing", record.id, module, "no title")
    elif title_words > TITLE_WORDS:
        find("form", record.id, module, f"title has {title_words} words, {TITLE_WORDS} at most")
    statement_words = len(record.statement.split()) if isinstance(record.statement, str) else 0
    if statement_words == 0:
        find("missing", record.id, module, "no statement")
    elif statement_words > STATEMENT_WORDS:
        find("form", record.id, module, f"statement has {statement_words} words, {STATEMENT_WORDS} at most")
    if not record.enforced_by:
        find("enforced", record.id, module, "no enforcing place named")
    if record.kind is None:
        find("missing", record.id, module, "no kind")
    elif record.kind not in KINDS:
        find("form", record.id, module, f"kind {record.kind!r} is not one of {', '.join(KINDS)}")
    if record.kind not in KINDS_WITHOUT_LIMIT:
        if record.limit is None:
            find("missing", record.id, module, "no limit (the kind needs one)")
        elif not isinstance(record.limit, str) or not record.limit.strip():
            find("form", record.id, module, "limit is not a non-empty statement")
    elif record.limit is not None and (not isinstance(record.limit, str) or not record.limit.strip()):
        find("form", record.id, module, "limit is not a non-empty statement")
    check_bend(record, module, tier, find)
    if record.lift is None:
        find("missing", record.id, module, "no lift")
    elif record.lift not in LIFTS:
        find("form", record.id, module, f"lift {record.lift!r} is not one of {', '.join(LIFTS)}")
    if record.shown_by is None:
        find("missing", record.id, module, "no shown_by (the presets that show it)")
    elif not record.shown_by or not all(isinstance(name, str) and name.strip() for name in record.shown_by):
        find("form", record.id, module, "shown_by is not a non-empty tuple of preset names")
    if record.book is None:
        find("missing", record.id, module, "no book section")
    elif not isinstance(record.book, str) or not record.book.strip():
        find("form", record.id, module, "book is not a non-empty section name")


def check_bend(record, module, tier, find):
    if record.bend is None:
        find("missing", record.id, module, "no bend (a bend id, or NoBend with its reason)")
    elif isinstance(record.bend, NoBend):
        if not isinstance(record.bend.reason, str) or not record.bend.reason.strip():
            find("form", record.id, module, "NoBend has no reason")
    elif isinstance(record.bend, str):
        found_bend = universe.BENDS.get(record.bend)
        if found_bend is None:
            find("form", record.id, module, f"bend {record.bend} is not registered in simulation/epistemic/universe.py")
        elif str(found_bend.tier) != tier:
            find("form", record.id, module, f"bend {record.bend} is of tier {found_bend.tier}, not {tier}")
    else:
        find("form", record.id, module, "bend is neither a bend id nor NoBend(reason)")


def unwrap(obj):
    """A property, staticmethod or classmethod's function, whose source inspect can read."""
    if isinstance(obj, property):
        return obj.fget
    if isinstance(obj, (staticmethod, classmethod)):
        return obj.__func__
    return obj


def check_enforcement(record, module, find):
    """Each enforced_by place resolves and its source cites the id on the line of its check."""
    for place in record.enforced_by:
        obj, reason = resolve(place)
        if obj is None:
            find("enforced", record.id, module, f"{place} does not resolve: {reason}")
            continue
        obj = unwrap(obj)
        try:
            source = inspect.getsource(obj)
        except (TypeError, OSError) as error:
            find("enforced", record.id, module, f"{place} has no readable source ({error.__class__.__name__})")
            continue
        if not cites(source, record.id):
            find("citation", record.id, module, f"{place} does not cite {record.id}")


def main(argv):
    parser = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    commands = parser.add_subparsers(dest="command", required=True)
    lint_command = commands.add_parser("lint", help="lint the records of the tiers named")
    lint_command.add_argument("tiers", help="a tier, e.g. 0, 11a, or several separated by commas: 0,1")
    arguments = parser.parse_args(argv[1:])
    tiers = [tier.strip() for tier in arguments.tiers.split(",") if tier.strip()]
    findings = lint(tiers)
    for line in findings:
        print(line)
    print(f"{len(findings)} findings in tier {', '.join(tiers)}")
    return 1 if findings else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
