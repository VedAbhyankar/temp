"""Tier 14b.3: hydrogen's levels in a uniform magnetic field, and the normal Zeeman triplet of H-alpha (A14b.13 to A14b.17).

Tier 14b's Schrodinger levels have no magnetic term. A uniform field therefore leaves each level's 2l + 1 states at one
energy, and no line of hydrogen splits. The trigger tests state that in 14b's own vocabulary: at one tesla the three m
states of 2p part by mu_B B, and the transitions of H-alpha split into a triplet. The other tests check each step of
the derivation in zeeman.py: the Larmor frequency, the dipole selection rule from the spherical harmonics, the
bohr magneton from the record, the reduced-mass term, the diamagnetic bound, and the spin as the model error.
"""

import math

import pytest

from engine.tier0_kinematics_scalar.records import CODATA_2022, CODATA_2022_DEFINED, G_FACTOR_ANOMALY
from engine.tier14b_atom import orbital, selection, zeeman
from engine.tier14b_atom.angular import sphere_quadrature


def test_the_trigger_at_one_tesla_the_three_m_states_of_2p_part_where_14b_keeps_one_level():
    # 14b: the 2p states (n = 2, l = 1) of m = -1, 0, 1 share one energy; the field splits them by mu_B B m (A14b.13)
    shifts = [zeeman.orbital_shift(m, 1.0) for m in (-1, 0, 1)]
    assert shifts[0] < shifts[1] < shifts[2]
    assert shifts[1] == 0.0
    assert shifts[2] == pytest.approx(zeeman.bohr_magneton(), rel=1e-12)


def test_the_trigger_at_one_tesla_h_alpha_splits_into_a_normal_triplet_with_delta_m_0_and_plus_minus_1():
    # 14b: H-alpha is one line; in the field its components lie at -k, 0 and +k with k = mu_B B / hc (A14b.14)
    triplet = zeeman.normal_triplet(1.0)
    assert sorted(triplet) == [-1, 0, 1]
    assert triplet[-1] < triplet[0] == 0.0 < triplet[1]
    assert triplet[1] == pytest.approx(zeeman.triplet_wavenumber_shift(1.0), rel=1e-12)
    assert triplet[-1] == pytest.approx(-triplet[1], rel=1e-12)


def test_the_dipole_matrix_elements_allow_only_delta_m_0_and_plus_minus_1_with_14b_s_l_rule():
    pairs = zeeman.dipole_pairs(3, 2)  # the pairs ((l_u, m_u), (l_l, m_l)) with a nonzero angular element (A14b.15)
    assert len(pairs) == 15  # 9 from 3d -> 2p, 3 from 3p -> 2s, 3 from 3s -> 2p
    assert {m_u - m_l for (_, m_u), (_, m_l) in pairs} == {-1, 0, 1}
    assert {(l_u, l_l) for (l_u, _), (l_l, _) in pairs} == {(u[1], l[1]) for u, l in selection.allowed_pairs(3, 2)}
    # the forbidden Delta m = 2 element vanishes for every component: 3d_{m=2} -> 2p_{m=0} needs q = 2, which is none
    assert abs(zeeman.dipole_element(2, 2, 1, 0, 1)) < 1e-12
    assert abs(zeeman.dipole_element(2, 2, 1, 0, 0)) < 1e-12
    assert abs(zeeman.dipole_element(2, 2, 1, 0, -1)) < 1e-12


def test_the_larmor_frequency_is_e_B_over_2_m_e_and_the_triplet_step_is_its_frequency_over_2_pi():
    omega = zeeman.larmor_angular_frequency(1.0)
    e, m_e = CODATA_2022_DEFINED["elementary charge"].value, CODATA_2022["electron mass"].value.value
    assert omega == pytest.approx(e / (2.0 * m_e), rel=1e-12)  # rad/s, omega_L = eB / 2 m_e
    step_wavenumber = omega / (2.0 * math.pi) / CODATA_2022_DEFINED["speed of light"].value
    assert step_wavenumber == pytest.approx(zeeman.triplet_wavenumber_shift(1.0), rel=1e-12)


def test_bohr_magneton_is_e_h_over_4_pi_m_e_from_the_codata_record_with_its_standard_uncertainty():
    e = CODATA_2022_DEFINED["elementary charge"].value
    h = CODATA_2022_DEFINED["Planck constant"].value
    record = CODATA_2022["electron mass"]
    m_e = record.value.value
    assert zeeman.bohr_magneton() == pytest.approx(e * h / (4.0 * math.pi * m_e), rel=1e-12)
    relative = zeeman.bohr_magneton_sigma() / zeeman.bohr_magneton()
    assert relative == pytest.approx(record.sigma.value / m_e, rel=1e-9)  # e and h are exact (A0.40)


def test_the_reduced_mass_term_is_the_first_omitted_term_of_the_normal_effect():
    m_e = CODATA_2022["electron mass"].value.value
    m_p = CODATA_2022["proton mass"].value.value
    assert zeeman.reduced_mass_factor() == pytest.approx(1.0 - m_e / m_p, rel=1e-12)  # g_L = 1 - m_e / m_p
    # the omitted shift at one tesla, cm^-1: the normal shift times m_e / m_p (A14b.16)
    omitted = zeeman.reduced_mass_shift_cm(1.0)
    assert omitted == pytest.approx(zeeman.triplet_wavenumber_shift(1.0) * 0.01 * m_e / m_p, rel=1e-12)
    assert 2.5e-4 < omitted < 2.6e-4


def test_the_field_is_refused_where_the_second_order_diamagnetic_term_passes_its_bound():
    zeeman.normal_triplet(1.0)  # the trigger field is within the first-order bound
    with pytest.raises(ValueError, match="A14b.13"):
        zeeman.normal_triplet(1.0e4)  # the diamagnetic term is then larger than the normal shift
    assert zeeman.diamagnetic_ratio(1.0) < 1e-3  # the model error carried at the trigger field


def test_the_mean_square_radius_formula_agrees_with_the_radial_solve():
    for n, l in ((3, 1), (3, 2)):
        o = orbital.eigenfunction(n, l)
        squared = [(j * o.h) ** 2 * uj * uj for j, uj in enumerate(o.u)]
        value = orbital._simpson(squared, o.h)  # <r^2> in bohr^2, the radial solve's own grid
        assert value == pytest.approx(zeeman.mean_square_radius(n, l), rel=1e-4)


def test_the_lande_factors_of_the_hydrogen_levels_are_exact_and_the_spin_is_the_anomalous_part():
    # with g_s = 2 exactly: g_J(2P_3/2) = 4/3 and g_J(2P_1/2) = 2/3 (the Lande formula, A14b.17)
    assert zeeman.lande_g(1, 1.5, g_s=2.0) == pytest.approx(4.0 / 3.0, abs=1e-15)
    assert zeeman.lande_g(1, 0.5, g_s=2.0) == pytest.approx(2.0 / 3.0, abs=1e-15)
    # the spin's g-factor from the record, 2 (1 + a_e), and the anomaly the normal effect leaves out
    assert zeeman.spin_g_factor() == pytest.approx(2.0 * (1.0 + G_FACTOR_ANOMALY.value.value), rel=1e-15)
    assert zeeman.spin_g_factor() - 2.0 == pytest.approx(2.0 * G_FACTOR_ANOMALY.value.value, rel=1e-12)


def test_the_anomalous_weak_field_size_at_one_tesla_is_stated_and_outside_its_own_validity():
    size = zeeman.anomalous_weak_field_size_cm(1.0)  # cm^-1, the largest weak-field shift beyond the normal triplet
    assert 0.37 < size < 0.38  # 0.80186 mu_B B for 2P3/2 - 3D3/2 (g = 4/3 and 4/5), 0.3744 cm^-1 at one tesla
    # at one tesla the triplet step exceeds the 2P fine interval (0.3658881 cm^-1, balmer.py): weak field fails here
    assert zeeman.triplet_wavenumber_shift(1.0) * 0.01 > 0.3658881
    assert size > 0.3658881  # the anomaly itself is larger than that interval
