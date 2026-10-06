"""Measured data set beside the theories.

Newton's constant of gravitation is measured, by torsion balances and atom
interferometers, to 22 parts per million: CODATA 2018 gives 6.674 30(15) x 10^-11
m^3 kg^-1 s^-2, the (15) one standard uncertainty in the last digits. The engine's
Tier 5 uses that value. A theory that predicted G 0.01 % higher would sit 4.4
standard uncertainties away: in tension, short of the 5 that physics asks before it
calls a disagreement. Older sources quote a probable error, the half-width holding
half the measurements, 0.6745 standard deviations. Every verdict here is
statistical, and is labelled so: no measurement proves a range.
"""

import pytest

from engine.tier0_kinematics_scalar.quantity import METRE, Dimension, decimal
from engine.tier5_gravitation.units import EARTH_GM, G
from simulation import data, readings
from simulation.datasets import DATASETS, find


def test_a_measured_constant_keeps_its_source_and_its_range_spans_three_standard_uncertainties():
    g = find("GRAVITATION")["G"]
    assert "CODATA" in g.source.citation and g.source.where
    assert abs(g.sigma.value - 1.5e-15) < 1e-30  # one standard uncertainty, as printed
    low, high = g.range.lower, g.range.upper
    assert low <= 6.67430e-11 - 3 * 0.00015e-11 and high >= 6.67430e-11 + 3 * 0.00015e-11
    assert high - low < 6 * 0.00015e-11 * (1 + 1e-9)  # three either side, no more
    with pytest.raises(ValueError, match="uncertainty above zero"):
        data.measured("c", "299792458", "0", METRE, g.source)  # a defined value is no measurement


def test_a_prediction_agrees_within_three_sigma_disagrees_beyond_five_and_is_in_tension_between():
    g = find("GRAVITATION")["G"]
    assert data.compare("CODATA's own value", G, g).verdict == "agrees"
    high = data.compare("0.01 % high", decimal("6.674967e-11", G.dimension), g)
    assert high.verdict == "in tension" and 4.4 < high.separation < 4.5
    widened = data.compare("0.01 % high, with G's range", G * 1.0001, g)
    assert widened.least < widened.separation  # a prediction's own range brings it nearer
    far = data.compare("0.02 % high", decimal("6.6756e-11", G.dimension), g)
    assert far.verdict == "disagrees" and far.least > data.DISCOVERY
    with pytest.raises(Exception):  # a length is no gravitational constant
        data.compare("a length", decimal("1", METRE), g)


def test_an_older_sources_probable_error_becomes_a_standard_uncertainty():
    source = data.Source("a nineteenth-century table", where="a row")
    old = data.measured("a figure", "100", "0.6745", METRE, source, kind="probable")
    assert abs(old.sigma.value - 1.0000151) < 1e-6  # 0.6745 / 0.67449
    with pytest.raises(ValueError, match="standard"):
        data.measured("a figure", "100", "1", METRE, source, kind="guessed")


def test_every_dataset_names_its_source_and_every_figure_its_uncertainty():
    for dataset in DATASETS:
        assert dataset.source.citation and dataset.title
        for measurement in dataset.measurements.values():
            assert measurement.source.citation and measurement.sigma.lower > 0.0


def test_the_engines_constants_are_the_figures_their_sources_print():
    found = find("GRAVITATION")
    assert G.value == found["G"].value.value
    assert EARTH_GM.value == found["Earth's GM"].value.value
    assert EARTH_GM.dimension == Dimension(length=3, time=-2)
    for constant, label in ((G, "G"), (EARTH_GM, "Earth's GM")):  # three sigma, as A0.40 asks
        sigma = found[label].sigma.value
        assert abs(constant.radius - data.SIGMAS * sigma) <= 1e-12 * constant.radius


def test_a_presets_evidence_reads_as_rows_with_statistical_verdicts():
    class Shown:  # a preset's evidence: what it sets beside its theories
        @staticmethod
        def evidence(scene):
            g = find("GRAVITATION")["G"]
            return [("Tier 5's G", G, g), ("0.02 % high", decimal("6.6756e-11", G.dimension), g)]

    rows = readings.evidence(None, Shown)
    assert [row["verdict"] for row in rows] == ["agrees", "disagrees"]
    assert all(row["statistical"] and row["source"] for row in rows)
    assert readings.evidence(None, object()) == []
