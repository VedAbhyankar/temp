"""The W boson's mass at tree level, from G_F, α and m_Z (A17d.1).

The tree relation of the W and Z exchanges, with the Fermi constant as the four-fermion
limit of the W's coupling, is

    m_W² (1 − m_W²/m_Z²) = A,   A = π α / (√2 G_F).

Solving the quadratic in m_W² gives two roots, and the one above m_Z/2 is

    m_W² = (m_Z²/2) (1 + √(1 − 4A/m_Z²)).

The loop corrections (Δr) are left out: the tree value is the input's own, with α at m_Z.
"""

TIER = (17, "d")  # the tier that introduced this module

import math

from mathematics.core.quantity import sqrt


def tree_w_mass(z_energy, fermi_constant, alpha):
    """m_W at tree level (A17d.1): the root of m_W²(1 − m_W²/m_Z²) = πα/(√2 G_F) above m_Z/2."""
    a_big = alpha * (math.pi / math.sqrt(2.0)) / fermi_constant  # A, in J²
    z_squared = z_energy * z_energy
    root = sqrt(((a_big * -4.0) / z_squared) + 1.0)
    w_squared = (z_squared * 0.5) * (root + 1.0)
    return sqrt(w_squared)


def loop_residual(w_mass, z_energy, fermi_constant, alpha_zero):
    """Δr, the loop correction a measured W mass implies (A17d.1; PDG 2026 eq. (10.42b)):
    m_W²(1 − m_W²/m_Z²) = A/(1 − Δr) with A = πα(0)/(√2 G_F), so Δr = 1 − A/(m_W²(1 − m_W²/m_Z²))."""
    a_big = alpha_zero * (math.pi / math.sqrt(2.0)) / fermi_constant  # A, in J², at α(0)
    w_squared = w_mass * w_mass
    tree_side = w_squared * (((w_squared / (z_energy * z_energy)) * -1.0) + 1.0)  # m_W²(1 − m_W²/m_Z²), J²
    return (tree_side - a_big) / tree_side  # A17d.1: 1 − A/tree_side, the loops' Δr
