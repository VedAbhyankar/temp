"""Tier 16b's engine assumptions, the ones the Dirac levels bring, in Tier 0's form.

A16b.1 is the reduced-mass approximation: the one-electron Dirac levels with mu for m, the recoil
correction outside it and bounded by its scale. A16b.2 is the form of the levels: a function of n
and j alone, so 2S1/2 and 2P1/2 are degenerate and the Lamb shift is the residual Tier 17b
explains. Each is enforced on the line of its check, which cites its id.
"""

from engine.tier0_kinematics_scalar.assumptions import Assumption

_PKG = "engine.tier16b_fine_structure"
_TESTS = "tests/test_tier16b_levels.py::"
_ASSUMPTIONS = "tests/test_tier16b_assumptions.py::"

ASSUMPTIONS = (
    Assumption(
        "A16b.1",
        "The one-electron Dirac levels hold with the reduced mass for m; recoil is outside and bounded",
        "The electron and the proton are one body of mass mu = m_e M / (m_e + M) for the Dirac levels. "
        "The recoil correction of order (m/M) alpha^4 m c^2 is not in the levels: its scale, 6.4e-3 "
        "cm^-1 for hydrogen, bounds the residual against measurement, and a residual beyond it is refused.",
        [
            f"{_PKG}.fine_structure.check_recoil_scale",
        ],
        [
            f"{_ASSUMPTIONS}test_a_residual_beyond_the_recoil_scale_is_refused",
            f"{_TESTS}test_the_splitting_residual_lies_within_the_recoil_scale",
        ],
    ),
    Assumption(
        "A16b.2",
        "The Dirac levels depend on n and j alone; the orbital number does not enter",
        "E_nj is a function of n and j = l +- 1/2 only, so 2S1/2 and 2P1/2 are one level in Dirac's "
        "theory. Their measured shift, the Lamb shift, is not in the levels and is the residual of "
        "lamb_residual_mhz, which Tier 17b explains.",
        [
            f"{_PKG}.dirac.check_levels",
            f"{_PKG}.fine_structure.lamb_residual_mhz",
        ],
        [
            f"{_ASSUMPTIONS}test_a_level_with_j_outside_its_range_is_refused",
            f"{_TESTS}test_two_s_and_two_p_one_half_are_one_dirac_level",
        ],
    ),
)
