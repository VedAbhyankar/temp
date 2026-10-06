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
