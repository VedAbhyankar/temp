"""Tier 18b: Big Bang nucleosynthesis, the classic estimate before the network (slice 8).

Trigger, in Tier 18a's vocabulary: the expansion H(T) of the radiation era, with Tier 14e's binding energies, cannot say
how much helium the first minutes leave. The neutron-to-proton ratio freezes out where the weak rate meets H(T), the
free neutrons decay until deuterium survives the photons, and then Y_p = 2 (n/p)/(1 + n/p).
"""

import math

import pytest

from engine.tier18a_cosmology.nucleosynthesis import (
    DEUTERON_BINDING_MEV,
    NEUTRON_PROTON_MASS_DIFFERENCE_MEV,
    ZETA_3,
    deuterium_temperature_mev,
    expansion_rate_per_s,
    freeze_out_temperature_mev,
    helium_mass_fraction_from_freeze_out,
    neutron_proton_ratio_at_freeze_out,
    weak_rate_per_s,
)

ETA_BBN = 6.12e-10  # the baryon-to-photon ratio of the PDG BBN review's Planck value (eta_10 = 6.12 +- 0.04)


def test_the_radiation_era_expansion_rate_at_one_mev_is_about_0_68_per_second():  # A18b.1
    assert expansion_rate_per_s(1.0) == pytest.approx(0.677, rel=5e-3)


def test_the_neutron_proton_mass_difference_is_the_codata_value():  # A18b.2
    assert NEUTRON_PROTON_MASS_DIFFERENCE_MEV == pytest.approx(1.2933325, rel=1e-6)


def test_the_freeze_out_temperature_is_where_the_weak_rate_equals_the_expansion():  # A18b.2
    t_f = freeze_out_temperature_mev()
    assert weak_rate_per_s(t_f) / expansion_rate_per_s(t_f) == pytest.approx(1.0, rel=1e-9)


def test_the_neutron_proton_ratio_at_freeze_out_follows_the_boltzmann_factor():  # A18b.2
    t_f = freeze_out_temperature_mev()
    assert neutron_proton_ratio_at_freeze_out(t_f) == pytest.approx(
        math.exp(-NEUTRON_PROTON_MASS_DIFFERENCE_MEV / t_f), rel=1e-12
    )


def test_the_deuterium_temperature_is_where_the_photons_above_its_binding_equal_the_baryons():  # A18b.4
    t_d = deuterium_temperature_mev(ETA_BBN)
    x = DEUTERON_BINDING_MEV / t_d
    assert math.exp(-x) * (x * x + 2.0 * x + 2.0) == pytest.approx(2.0 * ZETA_3 * ETA_BBN, rel=1e-6)


def test_the_classic_freeze_out_at_one_sixth_gives_the_helium_fraction_near_the_bbn_value():  # A18b.5
    t_one_sixth = NEUTRON_PROTON_MASS_DIFFERENCE_MEV / math.log(6.0)  # n/p = 1/6 at this temperature
    y_p = helium_mass_fraction_from_freeze_out(t_one_sixth, ETA_BBN)
    assert 0.24 < y_p < 0.27  # the classic estimate; the network's 0.2470 +- 0.0002 is compared in the next slice


def test_the_standard_form_with_unit_prefactor_overshoots_the_helium_fraction():  # A18b.2, A18b.5
    t_f = freeze_out_temperature_mev(prefactor=1.0)
    assert helium_mass_fraction_from_freeze_out(t_f, ETA_BBN) > 0.4  # the prefactor is the model error (A18b.2)
