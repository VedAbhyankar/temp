"""Builders of the engine's arguments from a program's values (W1's `build`, K3 and K13).

A template's `build` names a function here or in an engine module; the lowering passes the builder's arguments as the
template's `build_args` name them, and the run makes the builder's object as the Scene's argument `build_as` (`path`
where the template gives none). A builder takes the form's values as the engine gives them (Quantity, Vector, text).
"""

from mathematics.quantity import Quantity


def _coordinates(value) -> list:
    """One coordinate or a list of them, as the Scene takes a system's coordinates: a list of quantities."""
    if isinstance(value, Quantity):
        return [value]
    return list(value)


def start_state(q, rate) -> tuple:
    """The start of a system in generalized coordinates (A10.17): (q, q_dot), each a list with one quantity per
    coordinate. `q` and `rate` are the program's `start` and `start_rate` lists (Tier 10, sprint K13)."""
    return _coordinates(q), _coordinates(rate)
