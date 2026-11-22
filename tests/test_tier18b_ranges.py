"""Tier 18b: the ranges of the classic estimate (slice 8, sprint 3, A18b.6).

Trigger, in Tier 18a's vocabulary: the estimate's outputs (T_f, n/p, t_f, t_D, the lifetime and Y_p) print as bare floats,
with no width from the measured inputs g_A, |V_ud| and G_F, and with the fine-structure constant quoted from Tier 14e.
This sprint reads the constant from Tier 0's CODATA 2022 record instead. Each input's range (three standard uncertainties either side, the
records' convention) is carried through the chain as a Quantity, and the outputs are the image of the input box.
"""

import pytest

from physics.kinematics.records import CODATA_2022
from physics.cosmology.nucleosynthesis.nucleosynthesis import (
    FINE_STRUCTURE,
    FINE_STRUCTURE_RANGE,
    G_A,
    G_A_RANGE,
    GF_PER_GEV_SQUARED,
    GF_RECORD,
    V_UD,
    V_UD_RANGE,
    baryon_to_photon_eta,
    estimate_ranges,
    freeze_out_temperature_mev,
    helium_mass_fraction_from_freeze_out,
    neutron_proton_ratio_at_freeze_out,
)

ETA_BBN = baryon_to_photon_eta(0.02237)  # the PDG BBN review's Planck baryon density (A18b.3)


def test_the_fine_structure_constant_is_read_from_the_codata_2022_record():  # A18b.2
    assert FINE_STRUCTURE == CODATA_2022["fine-structure constant"].value.value
    assert FINE_STRUCTURE_RANGE.lower < FINE_STRUCTURE < FINE_STRUCTURE_RANGE.upper


def test_the_fermi_constant_carries_its_standard_uncertainty_of_six_in_the_last_digit():  # A18b.2
    assert GF_RECORD.sigma.value == pytest.approx(6e-12, rel=1e-12)


def test_the_ranges_bracket_each_nominal_value_and_carry_a_width():  # A18b.6
    r = estimate_ranges()
    for name in ("freeze_out_temperature", "neutron_proton_at_freeze_out", "helium_mass_fraction",
                 "neutron_lifetime_bare", "freeze_out_time", "neutron_proton_at_deuterium"):
        q = r[name]
        assert q.lower < q.value < q.upper, name
        assert q.radius > 0.0, name


def test_the_deuterium_time_takes_its_width_from_eta_alone_and_falls_as_eta_rises():  # A18b.6
    # t_D depends on eta alone (A18b.4): a larger eta raises T_D, so the bottleneck opens earlier
    from physics.cosmology.nucleosynthesis.nucleosynthesis import (
        ETA_RANGE,
        age_s,
        deuterium_temperature_mev,
    )

    t_d = estimate_ranges()["deuterium_time"]
    assert t_d.lower < t_d.value < t_d.upper
    assert age_s(deuterium_temperature_mev(ETA_RANGE[1])) < t_d.value < age_s(deuterium_temperature_mev(ETA_RANGE[0]))


def test_the_helium_range_stays_inside_the_model_error_band_of_the_estimate():  # A18b.6
    y = estimate_ranges()["helium_mass_fraction"]
    assert 0.2 < y.lower < y.upper < 0.25


def test_every_output_is_monotone_along_each_input_so_the_corners_bound_it():  # A18b.6
    r = estimate_ranges()
    axes = (
        ("g_a", G_A_RANGE.lower, G_A_RANGE.upper),
        ("v_ud", V_UD_RANGE.lower, V_UD_RANGE.upper),
        ("g_f", GF_RECORD.range.lower, GF_RECORD.range.upper),
    )
    for name, lo, hi in axes:
        for s in (0.0, 0.25, 0.5, 0.75, 1.0):
            kw = {"g_a": G_A, "v_ud": V_UD, "g_f": GF_PER_GEV_SQUARED}
            kw[name] = lo + s * (hi - lo)
            t_f = freeze_out_temperature_mev(kw["g_a"], kw["v_ud"], g_f=kw["g_f"])
            n_f = neutron_proton_ratio_at_freeze_out(t_f)
            y = helium_mass_fraction_from_freeze_out(t_f, ETA_BBN)
            t_f_range = r["freeze_out_temperature"]  # in joules: one MeV is 1.602176634e-13 J, exact
            assert t_f_range.lower <= t_f * 1.602176634e-13 <= t_f_range.upper, (name, s)
            assert r["neutron_proton_at_freeze_out"].lower <= n_f <= r["neutron_proton_at_freeze_out"].upper, (name, s)
            assert r["helium_mass_fraction"].lower <= y <= r["helium_mass_fraction"].upper, (name, s)


def test_the_simpson_error_at_two_thousand_panels_lies_inside_the_thermal_margin():  # A18b.6
    from physics.cosmology.nucleosynthesis import nucleosynthesis as m

    t_f = freeze_out_temperature_mev()
    coarse = m.thermal_destruction_mev5(t_f)
    fine_panels = 4000
    original = m._simpson.__defaults__
    try:
        m._simpson.__defaults__ = (fine_panels,)
        fine = m.thermal_destruction_mev5(t_f)
    finally:
        m._simpson.__defaults__ = original
    assert abs(coarse - fine) / abs(fine) < m.THERMAL_RELATIVE


def test_the_monotone_chain_has_positive_slope_in_the_freeze_out_temperature_over_the_bracket():  # A18b.6
    from physics.cosmology.nucleosynthesis.nucleosynthesis import (
        NEUTRON_LIFETIME_S,
        NEUTRON_PROTON_MASS_DIFFERENCE_MEV as Q,
    )
    from physics.cosmology.nucleosynthesis.nucleosynthesis import (
        entropy_slope,
        hubble_through_annihilation,
    )

    for t in (0.1, 0.3, 0.68, 1.0, 2.0, 5.0):  # the freeze-out bracket of A18b.2
        dt_dt = -(1.0 + entropy_slope(t) / 3.0) / (hubble_through_annihilation(t) * t)  # dt/dT through the annihilation
        slope = Q / t**2 + dt_dt / NEUTRON_LIFETIME_S  # d ln(n/p_D) / dT_f, in 1/MeV
        assert slope > 0.0, t


def test_a18b_6_refuses_a_nominal_value_outside_its_corners():  # A18b.6
    from physics.cosmology.nucleosynthesis import nucleosynthesis as m

    with pytest.raises(ValueError, match="A18b.6"):
        m._range(1.0, [2.0, 3.0], m.THERMAL_RELATIVE)
