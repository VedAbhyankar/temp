"""Tier 14b.2: the Lyman-alpha line and the H-alpha components, against NIST's measured wavelengths (A14b.2, A14b.7).

The Schrodinger line of Lyman-alpha, 121.56845 nm in vacuum, lies from the measured 121.56699 nm by 7 standard
uncertainties of the measurement (its printed 0.00020 nm): beyond the 5 sigma that counts as a disagreement. The
first omitted term of the Schrodinger line's expansion, Dirac's alpha^2 shift of the 1s - 2p centre, is 1.247 cm^-1,
which is 0.0018 nm and larger than the separation; with it carried as the model error, the comparison agrees
(DATA.md: a model's own error is combined in quadrature, and refused only where the expansion breaks down).
"""

import pytest

from engine.tier0_kinematics_scalar.quantity import METRE, Quantity
from engine.tier14b_atom import series
from simulation.data import ModelError, compare
from simulation.datasets.hydrogen_series import HALPHA_COMPONENTS, HYDROGEN_SERIES, LYMAN_ALPHA_OBS

HALPHA_CENTRES_NM = sorted(
    line.value.value * 1e9 for line in HALPHA_COMPONENTS.measurements.values()
)  # the eight components, nm, air


def _lyman_prediction():
    return Quantity(series.schrodinger_wavelength_vacuum_nm(2, 1) * 1e-9, METRE, 0.0)


def _lyman_model_error():
    # the first omitted term, in wavelength: d lambda = lambda^2 d(1/lambda) (A14b.7)
    lam = series.schrodinger_wavelength_vacuum_nm(2, 1) * 1e-9
    size = lam * lam * series.centre_model_error_cm() * 100.0  # cm^-1 to m^-1
    return ModelError(Quantity(size, METRE, 0.0), "first omitted term",
                      "Dirac's alpha^2 shift of the 1s - 2p centre (engine/tier14b_atom/series.py, A14b.7)")


def test_the_schrodinger_lyman_alpha_disagrees_with_nist_without_the_first_omitted_term():
    row = compare("Schrodinger, reduced mass", _lyman_prediction(), HYDROGEN_SERIES[LYMAN_ALPHA_OBS])
    assert row.verdict == "disagrees", f"the separation is {row.separation} sigma"
    assert row.separation > 5.0  # about 7 sigma: the measured line lies below the Schrodinger line


def test_with_the_first_omitted_term_the_lyman_alpha_comparison_agrees():
    row = compare("Schrodinger, reduced mass", _lyman_prediction(), HYDROGEN_SERIES[LYMAN_ALPHA_OBS],
                  model_error=_lyman_model_error())
    assert row.verdict == "agrees", f"the separation is {row.separation} sigma"


def test_the_first_omitted_term_is_the_dirac_shift_of_the_centre_by_its_formula():
    assert series.lyman_alpha_centre_shift_cm() == pytest.approx(1.2472, abs=1e-4)  # cm^-1, labelled estimate


def test_the_schrodinger_h_alpha_lies_within_the_span_of_its_allowed_components():
    air = series.schrodinger_wavelength_air_nm(3, 2)
    assert HALPHA_CENTRES_NM[0] < air < HALPHA_CENTRES_NM[-1]
    assert HALPHA_CENTRES_NM[0] == pytest.approx(656.270970, abs=1e-6)
    assert HALPHA_CENTRES_NM[-1] == pytest.approx(656.290944, abs=1e-6)

