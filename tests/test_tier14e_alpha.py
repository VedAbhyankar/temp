"""Tier 14e's alpha decay by tunnelling: Gamow's model with the WKB probability (A14e.3).

Trigger (Tier 3 and Tier 13b's vocabulary): an alpha particle in a nucleus has less energy than
the Coulomb barrier outside the nucleus, yet the nucleus decays. Test: Q from the AME 2020 atomic
masses; the one-parameter model reproduces log10 of the measured half-lives of even-even
emitters (NUBASE 2020) within one decade; and the Geiger–Nuttall line, log10 t½ against Z/√Q,
has the slope the leading-order Gamow factor predicts.
"""

import math

import pytest

from physics.quantum.nuclei.alpha import (
    closed_form_gamow_integral,
    fit_r0,
    geiger_nuttall_fit,
    gamow_integral,
    half_life_model,
    leading_order_slope,
    q_value_mev,
)
from simulation.datasets.alpha_decay import EMITTERS
from simulation.datasets.nuclei import mass_excess_table

MASS_EXCESS = mass_excess_table()
BAND_DECADES = 1.0  # the stated band of the one-parameter model, in decades of t½


def _rows():
    """(name, Z, A, Q in MeV, measured t½ in s, its sigma in s) for each emitter."""
    rows = []
    for Z, A, name, measurement in EMITTERS:
        parent = MASS_EXCESS[(Z, A)][0]
        daughter = MASS_EXCESS[(Z - 2, A - 4)][0]
        helium = MASS_EXCESS[(2, 4)][0]
        Q = q_value_mev(parent, daughter, helium)
        rows.append((name, Z, A, Q, measurement.value.value, measurement.sigma.value))
    return rows


def test_the_q_values_match_the_known_alpha_energies():
    known = {"Po-212": 8.954, "Po-210": 5.407, "Ra-226": 4.871, "U-238": 4.270}
    by_name = {row[0]: row[3] for row in _rows()}
    for name, Q in known.items():
        assert abs(by_name[name] - Q) < 0.002, f"{name}: Q = {by_name[name]} MeV, not {Q}"


def test_the_gamow_quadrature_agrees_with_the_closed_form_to_its_stated_error():
    Z_daughter, A_parent, Q = 82, 212, 8.954
    R = 1.2 * A_parent ** (1.0 / 3.0)
    mu_c2 = 3727.379378 * 208 * 931.49410242 / (3727.379378 + 208 * 931.49410242)
    numeric, error = gamow_integral(Z_daughter, Q, R, mu_c2)
    exact = closed_form_gamow_integral(Z_daughter, Q, R, mu_c2)
    assert abs(numeric - exact) <= max(error, 1e-9), (numeric, exact, error)
    assert error / exact < 1e-6


def test_the_one_parameter_model_reproduces_log_half_life_within_one_decade():
    # The band is set before the fit. Po-210 is the one emitter outside it (about -1.2 decades):
    # the model has no shell or preformation term, and the exception is reported as it stands.
    rows = _rows()
    r0 = fit_r0(rows)
    residuals = {}
    for name, Z, A, Q, t, sigma in rows:
        residuals[name] = math.log10(half_life_model(Z, A, Q, r0)) - math.log10(t)
    outside = sorted(name for name, res in residuals.items() if abs(res) >= BAND_DECADES)
    assert outside == ["Po-210"], f"r0 = {r0} fm; residuals (decades) {residuals}"


def test_the_geiger_nuttall_line_follows_the_model_line_and_sits_below_the_leading_order():
    rows = _rows()
    r0 = fit_r0(rows)
    data = geiger_nuttall_fit([(Z - 2, Q, math.log10(t)) for _, Z, _, Q, t, _ in rows])
    model = geiger_nuttall_fit(
        [(Z - 2, Q, math.log10(half_life_model(Z, A, Q, r0))) for _, Z, A, Q, _, _ in rows]
    )
    assert abs(data["slope"] - model["slope"]) / model["slope"] < 0.10, (data, model)
    # The finite radius lowers the slope below Gamow's R -> 0 value (leading_order_slope).
    assert model["slope"] < leading_order_slope(), (model, leading_order_slope())


def test_a_nonzero_angular_momentum_is_refused():  # A14e.3
    with pytest.raises(ValueError, match="A14e.3"):
        half_life_model(84, 212, 8.954, 1.2, l=1)


def test_a_radius_outside_the_barrier_is_refused():  # A14e.3
    with pytest.raises(ValueError, match="A14e.3"):
        gamow_integral(82, 8.954, 60.0, 3700.0)
