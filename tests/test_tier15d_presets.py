"""Tier 15d's preset, dataset and cumulative periastron shift: the run's figures, and the figures the
explainer prints, checked against the engine."""

import math

from mathematics.core.quantity import SECOND, Quantity
from simulation.datasets.hulse_taylor import ADVANCE, ECCENTRICITY, EINSTEIN_DELAY, PERIOD
from physics.relativity.general.inspiral import (
    cumulative_periastron_shift,
    timing_period_derivative,
)
from simulation.observables import readings
from simulation.datasets import find
from simulation.presets import find_preset
from simulation.presets.tier15d import hulse_taylor_decay
from simulation.scene import Scene

YEAR = 365.25 * 86400.0
EXPLAINER = find_preset("HULSE_TAYLOR_DECAY").explainer


def test_the_decay_evidence_puts_newton_out_and_the_quadrupole_in():
    """Two rows against the one measurement: Tier 5's zero disagrees, Tier 15d's prediction agrees."""
    preset = find_preset("HULSE_TAYLOR_DECAY")
    scene = Scene()
    hulse_taylor_decay(scene)
    rows = readings.evidence(scene, preset)
    verdicts = {row["theory"].split(":")[0]: row["verdict"] for row in rows}
    assert verdicts == {"Tier 5": "disagrees", "Tier 15d": "agrees"}


def test_the_dataset_holds_the_figures_as_printed_with_their_uncertainties():
    data = find("HULSE_TAYLOR")
    intrinsic = data["intrinsic period derivative Ṗ_b^intr"]
    assert intrinsic.value.value == -2.398e-12
    assert math.isclose(intrinsic.sigma.value, 0.004e-12)
    assert math.isclose(data["mass of the pulsar"].value.value, 1.438)
    assert math.isclose(data["orbital period P_b"].value.value, 0.322997448918 * 86400.0, rel_tol=1e-12)


def test_the_predicted_decay_agrees_with_the_printed_ratio():
    prediction = timing_period_derivative(ADVANCE, EINSTEIN_DELAY, PERIOD, ECCENTRICITY)
    ratio = -2.398e-12 / prediction.value
    assert abs(ratio - 0.9983) < 3 * 0.0016


def test_the_cumulative_shift_is_a_parabola_in_time():
    """Doubling the elapsed time quadruples the shift, since δt = (1/2) Ṗ t² / P_0."""
    rate = timing_period_derivative(ADVANCE, EINSTEIN_DELAY, PERIOD, ECCENTRICITY)
    one = cumulative_periastron_shift(rate, PERIOD, Quantity(10 * YEAR, SECOND)).value
    two = cumulative_periastron_shift(rate, PERIOD, Quantity(20 * YEAR, SECOND)).value
    assert math.isclose(two / one, 4.0, rel_tol=1e-12)


def test_the_shift_from_1975_to_2015_is_the_figure_the_explainer_prints():
    """The prediction's shift after 40 years: about -68.59 s, with 0.0016 s as one standard uncertainty."""
    rate = timing_period_derivative(ADVANCE, EINSTEIN_DELAY, PERIOD, ECCENTRICITY)
    shift = cumulative_periastron_shift(rate, PERIOD, Quantity(40 * 365.25 * 86400.0, SECOND))
    assert abs(shift.value - (-68.59)) < 0.005
    assert abs(shift.radius / 3 - 0.0016) < 0.0001
    assert "−68.59 s" in EXPLAINER


def test_the_explainer_prints_the_engine_figures():
    prediction = timing_period_derivative(ADVANCE, EINSTEIN_DELAY, PERIOD, ECCENTRICITY)
    assert f"{prediction.value / 1e-12:.5f}" == "-2.40263"
    assert "600 σ" in EXPLAINER and "1.16 σ" in EXPLAINER and "0.9981" in EXPLAINER
    assert "45 233" in EXPLAINER
