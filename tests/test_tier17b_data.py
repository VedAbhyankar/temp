"""Tier 17b's recorded figures: the dataset the trigger reads, and the constants the engine uses.

The anomaly is Fan et al. (2023), eq. (6). alpha^-1 and the electron radius are CODATA 2022 (NIST).
hbar c is checked against the exact SI values of h, c and e.
"""

import math

import pytest

from engine.tier17b_qed.constants import (
    ALPHA,
    ALPHA_INVERSE,
    ALPHA_INVERSE_UNCERTAINTY,
    CLASSICAL_ELECTRON_RADIUS_FM,
    HBAR_C_MEV_FM,
)
from simulation.datasets import find
from simulation.datasets.electron_anomaly import ELECTRON_ANOMALY


def test_the_anomaly_is_fan_et_al_2023_eq_6_with_its_printed_uncertainty():
    a_e = ELECTRON_ANOMALY["a_e"]
    assert a_e.value.value == pytest.approx(0.00115965218059, rel=1e-14)
    assert a_e.sigma.value == pytest.approx(1.3e-13, rel=1e-12)
    assert "eq. (6)" in a_e.source.where
    assert a_e.source.url == "https://doi.org/10.1103/PhysRevLett.130.071801"


def test_the_dataset_is_registered_under_its_key():
    assert find("ELECTRON_ANOMALY") is ELECTRON_ANOMALY


def test_the_engine_reads_the_recorded_codata_2022_alpha_and_its_uncertainty():
    recorded = ELECTRON_ANOMALY["alpha^-1"]
    assert ALPHA_INVERSE == pytest.approx(recorded.value.value, rel=1e-15)
    assert ALPHA_INVERSE_UNCERTAINTY == pytest.approx(recorded.sigma.value, rel=1e-12)
    assert "2022" in recorded.source.citation
    assert ALPHA == pytest.approx(1 / 137.035999177, rel=1e-15)


def test_hbar_c_follows_from_the_exact_si_values_of_h_c_and_e():
    h, c, e = 6.62607015e-34, 299792458.0, 1.602176634e-19  # exact since 2019
    hbar_c_mev_fm = h * c / (2 * math.pi * e) * 1e9  # 1 eV m = 1e9 MeV fm
    assert HBAR_C_MEV_FM == pytest.approx(hbar_c_mev_fm, rel=1e-8)


def test_the_classical_electron_radius_is_the_codata_2022_value():
    assert CLASSICAL_ELECTRON_RADIUS_FM == pytest.approx(2.8179403205, rel=1e-9)


def test_the_qed_terms_are_records_and_the_notes_print_them():
    from pathlib import Path

    from engine.tier0_kinematics_scalar import records
    from engine.tier17b_qed.constants import QED_TERMS

    assert ELECTRON_ANOMALY["a_e"] is records.G_FACTOR_ANOMALY  # one record with Tier 16b
    notes = (Path(__file__).resolve().parents[1] / "docs/tier_notes/tier17b.md").read_text(encoding="utf-8")
    for printed in ("1.181 241 456", "-1.912 245 764", "6.675 (192)", "+2.747 6e-12", "+1.692 7 (120)e-12",
                    "+0.030 53 (23)e-12"):
        assert printed in notes, printed
    assert QED_TERMS["A5"].sigma.value == 0.192 and QED_TERMS["A3"].basis == "maximum"

