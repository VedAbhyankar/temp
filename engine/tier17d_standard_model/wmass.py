"""The W boson's mass at tree level, from G_F, α and m_Z (A17d.1).

The tree relation of the W and Z exchanges, with the Fermi constant as the four-fermion
limit of the W's coupling, is

    m_W² (1 − m_W²/m_Z²) = A,   A = π α / (√2 G_F).

Solving the quadratic in m_W² gives two roots, and the one above m_Z/2 is

    m_W² = (m_Z²/2) (1 + √(1 − 4A/m_Z²)).

The loop corrections (Δr) are left out: the tree value is the input's own, with α at m_Z.
"""

import math

from engine.tier0_kinematics_scalar.quantity import sqrt


def tree_w_mass(z_energy, fermi_constant, alpha):
    """m_W at tree level (A17d.1): the root of m_W²(1 − m_W²/m_Z²) = πα/(√2 G_F) above m_Z/2."""
    a_big = alpha * (math.pi / math.sqrt(2.0)) / fermi_constant  # A, in J²
    z_squared = z_energy * z_energy
    root = sqrt(((a_big * -4.0) / z_squared) + 1.0)
    w_squared = (z_squared * 0.5) * (root + 1.0)
    return sqrt(w_squared)
