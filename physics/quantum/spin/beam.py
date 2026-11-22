"""A beam of spin one-half atoms measured along one direction, with the seed of its draws kept.

The engine draws nothing: the caller supplies the uniform draws, from random.Random(seed), and
the seed is recorded in the run, so the run is reproduced from it alone. The engine imports
no random module, which keeps it on the math module alone (the architecture check).
"""

TIER = (14, "c")  # the tier that introduced this module

from physics.quantum.spin.measurement import measure


class Run:
    """The outcomes (+1 or -1 per atom) of a beam measured along one direction, and the seed."""

    __slots__ = ("seed", "direction", "outcomes")

    def __init__(self, seed, direction, outcomes):
        self.seed = seed
        self.direction = direction
        self.outcomes = tuple(outcomes)

    def __repr__(self):
        return f"Run(seed={self.seed!r}, atoms={len(self.outcomes)})"


def measure_beam(seed, states, direction, uniforms):
    """Measure each atom's state along the direction, one uniform draw per atom."""
    if not isinstance(seed, int):
        raise TypeError(f"a run's seed is an integer, not {seed!r}")
    uniforms = list(uniforms)
    if len(uniforms) != len(states):
        raise ValueError(f"{len(states)} atoms need {len(states)} draws, not {len(uniforms)}")
    outcomes = [measure(state, direction, draw)[0] for state, draw in zip(states, uniforms)]
    return Run(seed, direction, outcomes)
