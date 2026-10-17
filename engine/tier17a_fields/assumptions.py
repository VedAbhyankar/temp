"""Every assumption Tier 17a's engine adds, with where it is enforced and checked.

The assumptions of Tiers 0 to 9 still hold.
"""

from engine.tier0_kinematics_scalar.assumptions import Assumption

_PKG = "engine.tier17a_fields"
_TESTS = "tests/test_tier17a_fields.py::"

ASSUMPTIONS = (
    Assumption(
        "A17a.1",
        "a free scalar field on a 1+1 lattice",
        "The field is free: massless, with no self-interaction, so each of its modes is an "
        "independent harmonic oscillator. Its ends are Dirichlet, u = 0 at the sites 0 and N + 1, "
        "and the lattice has N sites at spacing a, which cuts the wavenumbers off above pi / a. "
        "The modes are Tier 9's fixed-end chain (A9.16) with sqrt(k/m) = c / a. The box's length "
        "is L = (N + 1) a. A lattice has at least one site and a spacing above zero.",
        [
            f"{_PKG}.casimir._check",
            f"{_PKG}.casimir.continuum_casimir_energy",
        ],
        [
            f"{_TESTS}test_a_lattice_with_no_sites_or_no_spacing_is_refused_by_assumption_a17a_1",
            f"{_TESTS}test_a_classical_chain_has_zero_ground_energy_but_its_quantized_modes_do_not",
            f"{_TESTS}test_the_lattice_modes_are_the_tier_9_chains_fixed_end_modes",
        ],
    ),
)

TIER = 17  # the tier that first makes these assumptions (item 111: discovered by simulation/registry.py)
LAYER = "engine"
