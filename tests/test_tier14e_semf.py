"""Tier 14e's semi-empirical formula: the binding energy by atomic masses (A14e.1), the five
coefficients fitted to the measured AME 2020 nuclides with A >= 16, their residuals, and the
B/A peak near A = 56 to 62 (A14e.2)."""

import pytest

from physics.quantum.nuclei.binding import binding_energy_mev, electron_binding_mev
from physics.quantum.nuclei.semf import (
    A_MIN,
    FITTED,
    fit_coefficients,
    peak,
    residual_rms,
    semf_binding_mev,
)
from simulation.datasets.nuclei import NUCLEI, ame_rows

TRIGGER_ZA = ((1, 2), (2, 4), (6, 12), (26, 56), (28, 62), (82, 208), (92, 235), (92, 238))


def _pair(label):
    measurement = NUCLEI[label]
    return measurement.value.value, measurement.sigma.value


def _measured_rows():
    """(Z, A, B in MeV) for every measured AME 2020 nuclide with A >= A_MIN."""
    hydrogen = _pair("H-1 mass excess, keV")
    neutron = _pair("neutron mass excess, keV")
    rows = []
    for Z, N, A, _, excess, spread, measured in ame_rows():
        if measured and A >= A_MIN:
            B, _ = binding_energy_mev(Z, N, (float(excess), float(spread)), hydrogen, neutron)
            rows.append((Z, A, B))
    return rows


def test_the_fit_reproduces_the_stored_coefficients():
    refit = fit_coefficients(_measured_rows())
    assert len(refit) == 5
    assert all(abs(a - b) < 1e-4 for a, b in zip(refit, FITTED)), (refit, FITTED)


def test_the_least_squares_recovers_coefficients_from_exact_data():
    grid = [(Z, A) for A in range(A_MIN, 240, 7) for Z in range(max(1, A // 3), A // 2 + 1)]
    exact = [(Z, A, semf_binding_mev(Z, A, FITTED)) for Z, A in grid + list(TRIGGER_ZA)
             if A >= A_MIN]
    recovered = fit_coefficients(exact)
    assert all(abs(a - b) < 1e-7 for a, b in zip(recovered, FITTED)), recovered


def test_the_residuals_rms_on_the_measured_nuclides_is_about_three_mev():
    rms = residual_rms(_measured_rows())
    assert 3.2 < rms < 3.4, f"residual RMS {rms} MeV"


def test_the_bethe_weizsacker_peak_falls_at_56_to_62():
    A, Z, per_nucleon = peak()
    assert 56 <= A <= 62, f"B/A peaks at A = {A}, Z = {Z}, {per_nucleon} MeV"


def test_the_formula_refuses_a_nucleus_below_a_16():  # A14e.2
    with pytest.raises(ValueError, match="A14e.2"):
        semf_binding_mev(2, 4)


def test_a_fit_over_a_nucleus_below_a_16_is_refused():  # A14e.2
    with pytest.raises(ValueError, match="A14e.2"):
        fit_coefficients([(2, 4, 28.3), (26, 56, 492.3)])


def test_electron_binding_is_negligible_per_nucleon_for_the_trigger_nuclei():  # A14e.1
    for Z, A in TRIGGER_ZA:
        assert electron_binding_mev(Z) / A < 0.01, (Z, A)


def test_a_nucleus_whose_electron_binding_is_not_negligible_is_refused():  # A14e.1
    with pytest.raises(ValueError, match="A14e.1"):
        binding_energy_mev(300, 300, (0.0, 0.0), (7288.971064, 1e-5), (8071.31806, 4e-4))
