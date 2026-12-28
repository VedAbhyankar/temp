"""General first-principles physics solver kernel.

All core numerical engines live in this package with zero imports from `simulation.language` or
`simulation.scene`, composing through `WorldState` and `WorldRunner`.
"""

from simulation.solvers import action_ir, codegen, field_grid
from simulation.solvers.state import (
    ActionTerm,
    CouplingTerm,
    EnsembleTerm,
    EquationTerm,
    FieldEquationTerm,
    FieldSlot,
    FieldTerm,
    SpacetimeTerm,
    Term,
    WorldRunner,
    WorldState,
)

__all__ = [
    "ActionTerm",
    "CouplingTerm",
    "EnsembleTerm",
    "EquationTerm",
    "FieldEquationTerm",
    "FieldSlot",
    "FieldTerm",
    "SpacetimeTerm",
    "Term",
    "WorldRunner",
    "WorldState",
    "action_ir",
    "codegen",
    "field_grid",
]
