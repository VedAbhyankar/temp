"""Shared checks for an assumption registry: each entry names code that exists
and cites the entry's id, and tests that exist."""

import ast
import importlib
import inspect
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
        if assumption.id not in inspect.getsource(resolve(dotted))
    ]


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
