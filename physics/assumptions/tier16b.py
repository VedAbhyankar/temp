"""Tier 16b's engine assumptions, the ones the Dirac levels bring, in Tier 0's form.

A16b.1 is the reduced-mass approximation: the one-electron Dirac levels with mu for m, the recoil
correction outside it and bounded by its scale. A16b.2 is the form of the levels: a function of n
and j alone, so 2S1/2 and 2P1/2 are degenerate and the Lamb shift is the residual Tier 17b
explains. A16b.3 is the electron's anomaly at leading order, which closes the 2P splitting. Each is
enforced on the line of its check, which cites its id.
"""

from physics.assumptions.tier0 import Assumption

_PKG = "physics.quantum.fine_structure"
_TESTS = "tests/test_tier16b_levels.py::"
_ASSUMPTIONS = "tests/test_tier16b_assumptions.py::"
_ATOM = "tests/test_tier16b_atom.py::"

ASSUMPTIONS = (
    Assumption(
        "A16b.1",
        "The one-electron Dirac levels hold with the reduced mass for m; recoil is outside and bounded",
        "The electron and the proton are one body of mass mu = m_e M / (m_e + M) for the Dirac levels. "
        "The recoil correction beyond it is not in the levels; in the 2P splitting it is of order "
        "(m/M)^2 alpha^4 m c^2, 3.5e-6 cm^-1 for hydrogen (the (m/M) alpha^4 term depends on n alone), "
        "and with A16b.3's scale it bounds the residual after the anomaly; a residual beyond it is refused.",
        [
            f"{_PKG}.fine_structure.check_recoil_scale",
        ],
        [
            f"{_ASSUMPTIONS}test_a_residual_beyond_the_recoil_scale_is_refused",
            f"{_TESTS}test_the_residual_after_the_anomaly_lies_within_the_recoil_and_qed_scales",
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
    Assumption(
        "A16b.3",
        "The electron's anomaly enters the splitting at leading order only, as measured",
        "The spin-orbit factor g_s - 1 = 1 + 2 a_e adds a_e alpha^4 (mu^3 / m^2) c^2 / 16 to 2P3/2 - "
        "2P1/2, with a_e the measured CODATA value (Tier 17b derives it). Radiative terms of order "
        "alpha (Z alpha)^6 m c^2 / n^3, 5.7e-7 cm^-1 at n = 2, are outside and bound the residual with "
        "A16b.1's recoil scale; a residual beyond them is refused.",
        [
            f"{_PKG}.fine_structure.check_recoil_scale",
        ],
        [
            f"{_ASSUMPTIONS}test_a_residual_beyond_the_recoil_scale_is_refused",
            f"{_TESTS}test_the_residual_after_the_anomaly_lies_within_the_recoil_and_qed_scales",
        ],
    ),
    Assumption(
        "A16b.4",
        "A world's own fine-structure constant is a number above zero, read wherever alpha enters an atom",
        "A what-if world may bend alpha (CODATA 2018's value holds otherwise). It is a finite number above zero; Bohr's "
        "and Dirac's levels, the doublet and the tree's edge (Z alpha)^2 read it. An atom has Z >= 1 and 1 to 6 shells "
        "read.",
        [
            f"{_PKG}.atom.checked_alpha",
            "simulation.mixins.atom_world.AtomMixin.add_atom",
        ],
        [
            f"{_ATOM}test_alpha_is_bent_above_zero_and_the_levels_scale_as_z_alpha_squared",
        ],
    ),
    Assumption(
        "A16b.5",
        "A Dirac level of a point nucleus exists only while Z alpha is below j + 1/2",
        "Dirac's level holds sqrt((j + 1/2)^2 - (Z alpha)^2): real only below Z alpha = j + 1/2. The ground state "
        "E = m c^2 sqrt(1 - (Z alpha)^2) reaches zero at Z alpha = 1; past it the level is refused, and the reading "
        "names the refusal. A nucleus of finite size and the vacuum's pairs, which move the limit, are outside.",
        [
            f"{_PKG}.atom.dirac_level",
            f"{_PKG}.radial_dirac.start_angle",
            f"{_PKG}.radial_dirac.level",
        ],
        [
            f"{_ATOM}test_the_dirac_ground_state_falls_to_zero_at_z_alpha_one_and_is_refused_past_it",
            "tests/test_tier16b_radial_dirac.py::test_a_point_charge_past_z_alpha_one_has_no_regular_solution_for_kappa_minus_one",
            f"{_ATOM}test_the_doublet_agrees_with_its_leading_term_to_order_z_alpha_squared",
        ],
    ),
)

TIER = "16b"  # the tier that first makes these assumptions (item 111: discovered by simulation/epistemic/registry.py)
LAYER = "engine"
