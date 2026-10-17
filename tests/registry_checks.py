"""Shared checks for an assumption registry: each entry names code that exists
and cites the entry's id, and tests that exist."""

import ast
import importlib
import inspect
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


def resolve(dotted):
    """The object a dotted name names: the longest importable module prefix,
    then attributes."""
    parts = dotted.split(".")
    for cut in range(len(parts), 0, -1):
        try:
            found = importlib.import_module(".".join(parts[:cut]))
        except ModuleNotFoundError:
            continue
        for attribute in parts[cut:]:
            found = getattr(found, attribute)
        return found.fget if isinstance(found, property) else found
    raise ModuleNotFoundError(dotted)


def uncited_enforcers(registry):
    """(id, dotted name) for every enforcing name whose source does not cite the id."""
    return [
        (assumption.id, dotted)
        for assumption in registry
        for dotted in assumption.enforced_by
        if not cites(inspect.getsource(resolve(dotted)), assumption.id)
    ]


def cites(source, assumption_id):
    """Whether `source` names the id as a whole: A0.1 is no citation of A0.12."""
    return re.search(rf"(?<![\w.]){re.escape(assumption_id)}(?![\d])", source) is not None


def numbered(ids, tier):
    """Whether `ids` are A<tier>.<k> with k rising: a tier's assumptions are numbered
    in one sequence, in the order they were made (the first numbers went to the
    engine's, then the simulation's; later ones are appended, and none is renumbered)."""
    found = [re.fullmatch(rf"A{tier}\.(\d+)", i) for i in ids]
    if not ids or not all(found):
        return False
    numbers = [int(m.group(1)) for m in found]
    return all(a < b for a, b in zip(numbers, numbers[1:]))


def missing_tests(registry):
    """(id, reference) for every named test that does not exist."""
    missing = []
    for assumption in registry:
        for reference in assumption.checked_by:
            path, _, name = reference.partition("::")
            tree = ast.parse((ROOT / path).read_text(encoding="utf-8"))
            if name not in {
                node.name for node in ast.walk(tree) if isinstance(node, ast.FunctionDef)
            }:
                missing.append((assumption.id, reference))
    return missing


def sources_with_setters(dotted):
    """The source of the object `dotted` names, and of a property's setter too (a
    refusal of a write sits in the setter, which `resolve` does not reach)."""
    found = resolve(dotted)
    sources = [inspect.getsource(found)]
    parts = dotted.split(".")
    for cut in range(len(parts), 0, -1):
        try:
            owner = importlib.import_module(".".join(parts[:cut]))
        except ModuleNotFoundError:
            continue
        for attribute in parts[cut:]:
            owner = getattr(owner, attribute)
        if isinstance(owner, property) and owner.fset is not None:
            sources.append(inspect.getsource(owner.fset))
        break
    return sources


def unexplained(registry, pending=()):
    """Ids of the entries that neither say where their check is nor why none is possible.

    An entry is explained when its statement says "No line can check it" (no line
    can, and the reason follows) or "Checked by" (the line that holds it is named), or
    when some enforcing source has a raise line that cites the entry's id on that line.
    `pending` names entries a later sprint of the audit settles."""
    found = []
    for assumption in registry:
        if assumption.id in pending:
            continue
        if "No line can check it" in assumption.statement or "Checked by" in assumption.statement:
            continue
        cited = False
        for dotted in assumption.enforced_by:
            for source in sources_with_setters(dotted):
                for line in source.splitlines():
                    if ("raise" in line or "enforce(" in line) and cites(line, assumption.id):
                        cited = True
        if not cited:
            found.append(assumption.id)
    return found
