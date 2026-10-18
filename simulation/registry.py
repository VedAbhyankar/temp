"""The assumption registries, found by package, each one declared in its own module (owner item 111, consolidation section 4).

A registry is a module that declares three names: ASSUMPTIONS (its entries, each an engine Assumption), TIER (the tier
that first makes them: 11, or "11c" for a sub-tier, as the id says) and LAYER ("engine" or "simulation"). Registries
are found where they live:

- engine/tier<N>.../ packages: the modules named `assumptions` or `*_assumptions`;
- simulation/tier_assumptions/: one module per simulation tier;
- any top-level package named tier<N>... on sys.path, scanned the same way, so that a new tier adds only its own files.

Nothing shared names them. The order is the layer (engine, then simulation), then the tier (11 before 11c), then the
module's name; within one tier and layer that is the order the entries are written in, as before.

How to add a tier's assumptions: docs/tier_notes/tier1.md, "Reference", and docs/ASSUMPTIONS.md.
"""

import importlib
import pkgutil
import re
import sys
from collections import namedtuple

Registry = namedtuple("Registry", "layer tier module assumptions")

LAYER_ORDER = {"engine": 0, "simulation": 1}
TIER_PACKAGE = re.compile(r"^tier\d+[a-z_]*$")  # tier0_kinematics_scalar, tier11c_fields_that_move, tier13b_relativity
SIMULATION_REGISTRIES = "simulation.tier_assumptions"
REQUIRED = ("ASSUMPTIONS", "TIER", "LAYER")


def _is_registry_name(name):
    return name == "assumptions" or name.endswith("_assumptions")


def _candidate_names():
    """The dotted names of every module that may be a registry, found by iterating the packages."""
    names = []
    engine = importlib.import_module("engine")
    for info in pkgutil.iter_modules(engine.__path__):
        if info.ispkg and TIER_PACKAGE.match(info.name):
            package = importlib.import_module(f"engine.{info.name}")
            for module in pkgutil.iter_modules(package.__path__):
                if _is_registry_name(module.name):
                    names.append(f"engine.{info.name}.{module.name}")
    simulation = importlib.import_module(SIMULATION_REGISTRIES)
    for module in pkgutil.iter_modules(simulation.__path__):
        if not module.ispkg:
            names.append(f"{SIMULATION_REGISTRIES}.{module.name}")
    for entry in sys.path:  # a tier package on the path, as a new tier's own files
        if not entry:
            continue
        for info in pkgutil.iter_modules([entry]):
            if info.ispkg and TIER_PACKAGE.match(info.name) and info.name not in ("engine",):
                package = importlib.import_module(info.name)
                for module in pkgutil.iter_modules(package.__path__):
                    if _is_registry_name(module.name):
                        names.append(f"{info.name}.{module.name}")
    return names


def _tier_key(tier):
    """11 sorts before 11c, and 13 is one tier: (number, letter)."""
    found = re.fullmatch(r"(\d+)([a-z]?)", str(tier))
    if found is None:
        raise ValueError(f"a registry's TIER is a number, or a number and a letter, not {tier!r}")
    return int(found.group(1)), found.group(2)


def registries():
    """Every registry found, in order: the layer, the tier, then the module's name."""
    found, seen = [], set()
    for name in _candidate_names():
        if name in seen:
            continue
        seen.add(name)
        module = importlib.import_module(name)
        if not hasattr(module, "ASSUMPTIONS"):
            continue  # a module named like a registry that is not one (none today)
        missing = [attribute for attribute in REQUIRED if not hasattr(module, attribute)]
        if missing:
            raise ValueError(f"the registry {name} declares no {', '.join(missing)} (item 111)")
        if module.LAYER not in LAYER_ORDER:
            raise ValueError(f"the registry {name} has the layer {module.LAYER!r}; the layers are engine and simulation")
        found.append(Registry(module.LAYER, module.TIER, name, tuple(module.ASSUMPTIONS)))
    found.sort(key=lambda r: (LAYER_ORDER[r.layer], _tier_key(r.tier), r.module))
    return found
