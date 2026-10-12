"""Tier 17a: a free scalar field on a 1+1 lattice, its zero-point energy, and the Casimir energy.

The trigger is written in Tier 9's vocabulary. A chain of N masses and springs, fixed at
both ends, has normal modes w_n = 2 sqrt(k/m) sin(n pi / (2 (N + 1))). Classically its
ground state has zero energy. Quantized, each mode is an oscillator with levels
(n + 1/2) hbar w, so the ground state's zero-point energy E0 = sum (1/2) hbar w_n is not
zero, and it depends on the length L = (N + 1) a of the box.

Scenario: the lattice field with spacing a and Dirichlet ends has sqrt(k/m) = c / a. Its
Casimir energy, E0 minus the bulk and surface terms of the Euler-Maclaurin form of the sum,
approaches -pi hbar c / (24 L) as N grows, the 1+1 massless scalar result. Tolerance: the
relative deviation at N = 200, 400, 800 is below 1e-5, and it falls as N grows.
"""

from engine.tier0_kinematics_scalar.quantity import METRE, Quantity, decimal
from engine.tier2_dynamics.units import KILOGRAM
from engine.tier3_energy.units import JOULE
from engine.tier9_oscillation import chain
from engine.tier9_oscillation.units import LIGHT
from engine.tier17a_fields import casimir

SPACING = decimal(
    "1", METRE
)  # a lattice spacing of one metre keeps the sums' scale plain
MASS = decimal("1", KILOGRAM)


def stiffness_for(spacing):
    """k = m (c / a)^2, so that sqrt(k / m) = c / a in Tier 9's chain (the lattice field)."""
    speed = LIGHT / spacing
    return MASS * speed * speed


def test_a_classical_chain_has_zero_ground_energy_but_its_quantized_modes_do_not():
    modes = chain.normal_modes(6, MASS, stiffness_for(SPACING), "fixed")
    omegas = [omega for omega, _ in modes]
    zero_point = casimir.zero_point_energy(6, SPACING)
    summed = sum((casimir.HBAR * w * 0.5 for w in omegas), Quantity(0.0, JOULE))
    assert zero_point.value > 0.0
    assert abs(zero_point.value - summed.value) <= zero_point.radius + summed.radius


def test_the_lattice_modes_are_the_tier_9_chains_fixed_end_modes():
    modes = chain.normal_modes(12, MASS, stiffness_for(SPACING), "fixed")
    found = casimir.mode_frequencies(12, SPACING)
    for (omega, _), w in zip(modes, found):
        assert abs(omega.value - w.value) <= omega.radius + w.radius


def test_the_casimir_energy_approaches_minus_pi_hbar_c_over_24_L_as_the_chain_grows():
    deviations = []
    for count in (200, 400, 800):
        energy = casimir.casimir_energy(count, SPACING)
        length = casimir.box_length(count, SPACING)
        continuum = casimir.continuum_casimir_energy(length)
        ratio = energy.value / continuum.value
        deviations.append(abs(ratio - 1.0))
        assert abs(ratio - 1.0) < 1e-5, f"N = {count}: ratio {ratio!r}"
    assert deviations[0] > deviations[1] > deviations[2]


def test_the_casimir_force_is_the_negative_slope_of_the_continuum_energy():
    length = Quantity(1e-6, METRE)
    step = Quantity(1e-12, METRE)
    left = casimir.continuum_casimir_energy(length - step)
    right = casimir.continuum_casimir_energy(length + step)
    slope = (right.value - left.value) / (2.0 * step.value)
    force = casimir.casimir_force(length)
    assert abs(force.value + slope) <= 1e-6 * abs(slope)


def test_a_lattice_with_no_sites_or_no_spacing_is_refused_by_assumption_a17a_1():
    for count, spacing in ((0, SPACING), (5, Quantity(0.0, METRE))):
        try:
            casimir.zero_point_energy(count, spacing)
        except ValueError as error:
            assert "A17a.1" in str(error)
        else:
            raise AssertionError("A17a.1 must refuse this lattice")
