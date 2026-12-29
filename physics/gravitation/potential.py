"""Forces from potentials, by exact derivatives (A5.4, A5.18).

Derivation: docs/notes/tier_notes/tier5.md, "The potential, the field and the force".
"""

TIER = (5, "")  # the tier that introduced this module

from mathematics.analysis import calculus
from mathematics.analysis.calculus import Dual, sqrt

__all__ = ["Dual", "force_from", "sqrt"]


def force_from(potential_energy, position):
    """The force at `position`, in newtons, from a potential energy U in joules.

        F = -grad U

    The gradient is taken exactly, by dual numbers (calculus.gradient). (A5.4, A5.18)
    """
    return -calculus.gradient(potential_energy, position)
