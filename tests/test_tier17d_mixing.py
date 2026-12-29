"""Tier 17d.3 trigger scenarios (slice 21 of docs/project/plans/archive/phase_a_rest.md), in 17d's vocabulary.

Tier 17d's tree level has no quark mixing and no flavour symmetry: the Z's widths and the W mass are
computed for each fermion alone, so neither the first row of the CKM matrix nor the baryon octet's mass
relation can be stated, and the strong coupling is a single number at m_Z. These tests encode the three
leave-scenarios: the CKM matrix's unitarity as an operator identity, the first-row sum against the PDG's
measured elements, the Gell-Mann–Okubo relation with its residual, and the one-loop running of α_s with
its model error. They fail until ckm.py, octet.py and running.py exist.
"""

import math

from mathematics.linalg.operators import adjoint, product
from physics.fields.standard_model import ckm, octet, running


def test_the_ckm_matrix_is_unitary_as_an_operator_identity_to_its_proven_bound():
    # The angles are test inputs (not measured values): the identity holds for any angles and phase.
    v = ckm.ckm_operator(0.2243, 0.0400, 0.0038, 1.2)
    dagger_v = adjoint(v)
    p = product(dagger_v, v)
    # V† V contains the identity in every entry, each disc's radius being the proven bound.
    for i in range(3):
        for j in range(3):
            target = 1.0 if i == j else 0.0
            entry = p[i][j]
            assert math.hypot(entry.re - target, entry.im) <= entry.radius
    bound = ckm.unitarity_bound(v)
    assert 0.0 < bound < 1e-12


def test_the_first_row_sum_of_the_pdg_elements_is_one_minus_a_deficit_in_sigma():
    s = ckm.first_row_sum()
    assert abs(s.value - 0.998363) < 1e-6  # from the PDG's |V_ud|, |V_us| and |V_ub| as read
    sigma = ckm.first_row_sigma()
    deficit_in_sigma = (1.0 - s.value) / sigma
    assert 2.0 < deficit_in_sigma < 2.5  # about 2.2 σ; the PDG's own sum of the elements gives 2.3 σ
    assert ckm.FIRST_ROW_PDG_GLOBAL.value == 0.9984


def test_the_gell_mann_okubo_relation_holds_to_its_residual_and_model_error():
    r = octet.gmo_residual()
    # 2(m_N + m_Ξ) = 3 m_Λ + m_Σ with isospin averages: residual of the half-form about −13 MeV.
    assert -14.0 < r.value < -12.0
    assert r.model_error > 0.0
    assert abs(r.value) / r.model_error < 3.0  # the residual lies within a labelled model error of order


def test_one_loop_alpha_s_at_m_tau_and_at_ten_gev_with_the_two_loop_model_error():
    a_tau = running.alpha_s(1.77693, order=1)
    a_10 = running.alpha_s(10.0, order=1)
    assert 0.27 < a_tau.value < 0.29  # one loop at m_τ, through the m_b and m_c thresholds
    assert 0.17 < a_10.value < 0.18  # one loop at 10 GeV with n_f = 5
    assert 0.02 < a_tau.model_error < 0.05  # the two-loop term at m_τ, about 0.034
    assert 0.0 < a_10.model_error < 0.01  # about 0.005
