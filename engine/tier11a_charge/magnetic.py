"""Sources of the magnetic field B.

Derivation: docs/tier_notes/tier11a.md, "A current turns a needle" and "Lines that close".
"""

from engine.tier0_kinematics_scalar.quantity import require
from engine.tier1_vectors.vector import Vector
from engine.tier11a_charge.units import TESLA


class UniformMagneticField:
    """The same B everywhere, as near the centre of a long coil: B_z alone in a plane (A11.7)."""

    def __init__(self, field):
        require(field[0] if isinstance(field, Vector) else field, TESLA, "a magnetic field")
        self.field = field

    def field_at(self, at):
        return self.field
