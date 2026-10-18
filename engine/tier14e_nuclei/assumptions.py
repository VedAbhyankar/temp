"""Tier 14e's engine assumptions: the binding energy from atomic masses, and the fitted formula.

The assumptions of Tiers 0 to 13b still hold; these two are the ones the nuclear binding brings.
"""

from engine.tier0_kinematics_scalar.assumptions import Assumption

_PKG = "engine.tier14e_nuclei"
_TESTS = "tests/test_tier14e_semf.py::"
_ALPHA = "tests/test_tier14e_alpha.py::"

ASSUMPTIONS = (
    Assumption(
        "A14e.1",
        "The electrons are counted in the atomic masses, and their binding is not subtracted",
        "A nucleus's binding energy is B = Z·Δ(H) + N·Δ(n) − Δ(atom), from the mass excesses "
        "of the atoms, with the electrons on both sides. The electrons' own binding, which the "
        "atomic masses hold, is neglected: its Thomas–Fermi estimate, 0.7687 Z^(7/3) hartree, "
        "must stay under 0.01 MeV per nucleon, or the binding energy is refused.",
        [f"{_PKG}.binding.binding_energy_mev", f"{_PKG}.binding.electron_binding_mev"],
        [
            f"{_TESTS}test_electron_binding_is_negligible_per_nucleon_for_the_trigger_nuclei",
            f"{_TESTS}test_a_nucleus_whose_electron_binding_is_not_negligible_is_refused",
        ],
    ),
    Assumption(
        "A14e.3",
        "Alpha decay is Gamow's preformed alpha, in l = 0, outside point charges",
        "The alpha is preformed in a square well of radius R = r0 A^(1/3) and tunnels through "
        "the Coulomb barrier of the daughter's point charge, 2 Z_d k / r, outside R, in the "
        "WKB approximation with l = 0; the barrier must exist (R inside the turning point) and "
        "the Q-value must be positive.",
        [f"{_PKG}.alpha.half_life_model", f"{_PKG}.alpha.gamow_integral"],
        [
            f"{_ALPHA}test_a_nonzero_angular_momentum_is_refused",
            f"{_ALPHA}test_a_radius_outside_the_barrier_is_refused",
        ],
    ),
    Assumption(
        "A14e.2",
        "The semi-empirical formula is a fit, used for A of 16 and above",
        "The five coefficients of the Bethe–Weizsäcker formula are fitted by least squares to "
        "the measured AME 2020 binding energies with A ≥ 16; the formula is refused below "
        "A = 16, outside the range its coefficients were fitted on.",
        [f"{_PKG}.semf.semf_binding_mev", f"{_PKG}.semf.fit_coefficients"],
        [
            f"{_TESTS}test_the_formula_refuses_a_nucleus_below_a_16",
            f"{_TESTS}test_a_fit_over_a_nucleus_below_a_16_is_refused",
        ],
    ),
)

TIER = "14e"  # the tier that first makes these assumptions (item 111: discovered by simulation/registry.py)
LAYER = "engine"
