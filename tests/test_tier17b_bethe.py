"""Tier 17b's trigger for Bethe's 1947 estimate, in the vocabulary of Tiers 16b and 17b.

Tier 16b leaves hydrogen's 2S1/2 - 2P1/2 shift as the residual lamb_residual_mhz: Dirac's levels give
2S and 2P one energy, so the whole measured 1057.845 MHz (Lundeen and Pipkin 1981, the record
HYDROGEN_LEVELS) is outside them. Tier 17b's anomaly series (a_e) says nothing about why 2S lies above
2P. Bethe (1947, Phys. Rev. 72, 339, read from its scanned text layer) explains the shift by the
electron's interaction with the radiation field, a level shift of order alpha^5 m c^2, with a
logarithmic sum over the intermediate states up to a cutoff K. The trigger is that his estimate, with
the cutoff he takes, is set against the residual 16b leaves, with its model error beside it.
"""

from physics.quantum.fine_structure.fine_structure import lamb_residual_mhz
from physics.fields.qed.bethe import bethe_model_error_mhz, bethe_shift_mhz
from simulation.datasets.bethe_1947 import BETHE_1947
from simulation.datasets.hydrogen_lines import LAMB_SHIFT_MHZ, LAMB_SHIFT_SIGMA_MHZ

BETHE_PRINTED_MHZ = BETHE_1947["the 2S shift, Bethe's eq. (12)"].value.value / 1e6


def test_sixteen_b_leaves_the_whole_measured_shift_as_its_residual():
    # Dirac's 2S1/2 and 2P1/2 are one level (A16b.2), so the residual is the measured shift itself
    assert lamb_residual_mhz(LAMB_SHIFT_MHZ) == LAMB_SHIFT_MHZ
    assert 1057.8 < LAMB_SHIFT_MHZ < 1057.9
    assert abs(LAMB_SHIFT_SIGMA_MHZ - 0.009) < 1e-12


def test_bethe_s_estimate_with_his_inputs_reproduces_his_printed_1040_megacycles():
    # Bethe's inputs: the 2S average excitation 17.8 Ry (his eq. (12) text) and the cutoff K = m c^2
    estimate = bethe_shift_mhz(avg_excitation_ry=17.8, n=2)
    assert abs(estimate - BETHE_PRINTED_MHZ) / BETHE_PRINTED_MHZ < 0.005


def test_the_estimate_sits_within_the_cutoff_model_error_of_the_residual_16b_leaves():
    # K is not fixed by the leading-order estimate: a cutoff a factor 2 either way moves it by the model error
    estimate = bethe_shift_mhz(avg_excitation_ry=17.8, n=2)
    gap = abs(lamb_residual_mhz(LAMB_SHIFT_MHZ) - estimate)
    assert gap < bethe_model_error_mhz(n=2)
    assert 90.0 < bethe_model_error_mhz(n=2) < 100.0


def test_the_logarithm_is_the_cutoff_over_the_average_excitation_energy():
    # ln(K / <E>) with K = m c^2 and <E> = 17.8 Ry, from alpha: K / Ry = 2 / alpha^2 (Ry = alpha^2 m c^2 / 2)
    import math

    from physics.fields.qed.constants import ALPHA

    value = math.log(2.0 / ALPHA**2 / 17.8)
    assert abs(value - 7.65) < 0.01  # Bethe prints 7.63; the 0.02 is in his own rounding (see the notes)


def test_a_cutoff_below_the_average_excitation_is_refused_by_assumption_a17b_2():
    import pytest

    from physics.fields.qed.bethe import bethe_shift_mhz as shift

    with pytest.raises(ValueError, match="A17b.2"):
        shift(avg_excitation_ry=17.8, cutoff_over_mc2=0.0001)  # K far below <E>: no positive logarithm


def test_bethe_s_record_is_read_by_the_engine_and_matches_its_printed_figures():
    from physics.fields.qed.bethe import bethe_prefactor_mhz

    assert BETHE_1947["the prefactor of eq. (12)"].value.value / 1e6 == 136.0
    assert abs(bethe_prefactor_mhz(n=2) - 136.0) / 136.0 < 0.005
