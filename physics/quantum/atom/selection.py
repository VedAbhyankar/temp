"""Tier 14b.2: the electric-dipole selection rule for hydrogen's transitions, Delta l = +-1 (A14b.6).

A dipole transition between a level (n_u, l_u) and (n_l, l_l) is allowed only if |l_u - l_l| = 1. The dipole operator
r is a vector: it carries one unit of orbital angular momentum, so its matrix element between hydrogenic states
vanishes unless l' = l +- 1 (the angular part of the dipole rule; Bethe and Salpeter 1957, on the hydrogen atom).
The spin does not enter this rule: the fine-structure components of Tier 16 are split inside the allowed pairs and
add no new pair.

A pair is a tuple ((n_upper, l_upper), (n_lower, l_lower)). A level's l runs from 0 to n - 1.
"""

TIER = (14, "b")  # the tier that introduced this module

from physics.quantum.atom.radial_l import _check_level


def _levels(n):
    """The (n, l) pairs of shell n, l = 0 .. n - 1 (A14b.6: the bound states of the atom)."""
    _check_level(n, 0)
    return [(n, l) for l in range(n)]


def allowed_pairs(upper_n, lower_n):
    """The pairs of levels (n_upper, l_upper) -> (n_lower, l_lower) with |l_upper - l_lower| = 1 (A14b.6)."""
    return {
        (upper, lower)
        for upper in _levels(upper_n)
        for lower in _levels(lower_n)
        if abs(upper[1] - lower[1]) == 1  # A14b.6: the dipole rule, Delta l = +-1
    }


def forbidden_pairs(upper_n, lower_n):
    """The pairs of the two shells that the dipole rule refuses: every pair not allowed (A14b.6)."""
    every = {(upper, lower) for upper in _levels(upper_n) for lower in _levels(lower_n)}
    return every - allowed_pairs(upper_n, lower_n)
