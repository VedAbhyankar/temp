"""The force, the torque and the energy of a magnet, a point dipole, in a magnetic field (A11.11).

    U = -m . B;   F = grad(m . B), by dual numbers;   tau = m x B

Derivation: docs/notes/tier_notes/tier11a.md, "A current turns a needle".
"""

TIER = (11, "a")  # the tier that introduced this module

from mathematics.geometry.vector import Vector
from mathematics.analysis import calculus


def _dot(moment, field):
    """m . B: in space the dot product; in a plane m_z B_z (A11.7)."""
    return moment.dot(field) if isinstance(moment, Vector) else moment * field


def dipole_energy(moment, field):
    """U = -m . B (A11.11)."""
    return -_dot(moment, field)


def force_on_dipole(moment, at, field_at):
    """F = grad(m . B) at `at`, exact within its range by dual numbers (A11.11, A5.18).

    field_at: B as a function of a place
    """
    return calculus.gradient(lambda place: _dot(moment, field_at(place)), at)


def torque_on_dipole(moment, field):
    """tau = m x B, turning the moment toward B (A11.11); a magnet in space."""
    return moment.cross(field)
