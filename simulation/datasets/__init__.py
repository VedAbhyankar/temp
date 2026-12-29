"""The catalogue of measured datasets, each a module of its own with its full source.

A dataset is found by module (owner item 111): every module of this package that defines a Dataset at its top level
is in the catalogue, so a new dataset needs only its own module and no shared list. DATASETS holds them, in the order
of the modules' names; find(key) returns the one with that key. Each is also importable from this package by its
name, as before (`from simulation.datasets import FRICTION`).

How to add one, and the rules every figure follows: docs/guides/data.md.
"""

import importlib
import pkgutil

from simulation.epistemic.data import Dataset


def _discover():
    """(module name, attribute, dataset) for every top-level Dataset of every module of this package, once each."""
    found, seen = [], set()
    for info in sorted(pkgutil.iter_modules(__path__), key=lambda module: module.name):
        module = importlib.import_module(f"{__name__}.{info.name}")
        for name, value in vars(module).items():
            if isinstance(value, Dataset) and not name.startswith("_") and id(value) not in seen:
                seen.add(id(value))
                found.append((info.name, name, value))
    return tuple(found)


_FOUND = _discover()
DATASETS = tuple(dataset for _, _, dataset in _FOUND)
for _module, _name, _dataset in _FOUND:
    if _name in globals():  # two modules naming one dataset the same would hide one: refused
        raise ImportError(f"the dataset name {_name} is in {_module} and already in the catalogue")
    globals()[_name] = _dataset


def find(key):
    """The dataset with this key; KeyError if there is none."""
    for dataset in DATASETS:
        if dataset.key == key:
            return dataset
    raise KeyError(f"no dataset {key!r}")
