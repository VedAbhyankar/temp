"""Pure I4 Form-value to engine-object materialization (W5).

Extracted from `simulation/language/analysis/run.py` so `simulation/language/lowering/action.py` evaluates rigid
shapes and value pools without importing `Scene` or the runtime execution module.
"""

from __future__ import annotations

import importlib

from mathematics.geometry.vector import Vector
from simulation.language.lowering import form as F

NONE = "none"


def to_engine_value(value, names, pool=None):
    """Materialize a Form value as its corresponding runtime Quantity, Vector, or physics object."""
    if isinstance(value, F.QuantityValue):
        if pool is None:
            return value.to_quantity()
        key = (value.value.hex(), value.lower.hex(), value.upper.hex(), value.dimension, value.angle)
        if key not in pool:
            pool[key] = value.to_quantity()
        return pool[key]
    if isinstance(value, F.Vector):
        return Vector(*(to_engine_value(component, names, pool) for component in value.components))
    if isinstance(value, F.Text):
        return value.text
    if isinstance(value, F.Pair):
        return (to_engine_value(value.low, names, pool), to_engine_value(value.high, names, pool))
    if isinstance(value, F.Count):
        return value.n
    if isinstance(value, F.Switch):
        return value.on
    if isinstance(value, F.Word):
        return None if value.word == NONE else value.word
    if isinstance(value, F.Reference):
        return names[(value.kind, value.name)]
    if isinstance(value, F.Anchor):
        place = names[("place", value.reference.name)]
        if value.offset is None:
            return place
        return place + to_engine_value(value.offset, names, pool)
    if isinstance(value, F.Build):
        module, _, attribute = value.builder.rpartition(".")
        builder = getattr(importlib.import_module(module), attribute)
        return builder(**{name: to_engine_value(part, names, pool) for name, part in value.args.items()})
    raise NotImplementedError(f"a value of the kind {type(value).__name__} has no engine value yet (W5)")
