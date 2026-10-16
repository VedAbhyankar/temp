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

import math

import pytest

from engine.tier0_kinematics_scalar.quantity import (
    DIMENSIONLESS,
    METRE,
    SECOND,
    Dimension,
    Quantity,
    decimal,
)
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


def test_a_stated_maximum_becomes_a_standard_uncertainty_by_the_rectangular_rule():
    # Wong's dry air at 0 C: 331.29 m/s, its error at most 200 ppm, 0.066258 m/s. Read as a
    # rectangular distribution of half-width a, sigma = a / sqrt(3) = 0.0382541 m/s.
    source = data.Source("G. S. K. Wong, J. Acoust. Soc. Am. 79, 1359 (1986)", where="abstract")
    air = data.measured("c", "331.29", "0.066258", METRE / SECOND, source, kind="maximum")
    assert abs(air.sigma.value - 0.066258 / math.sqrt(3)) < 1e-15 and air.basis == "maximum"
    assert air.sigma.lower <= 0.066258 / math.sqrt(3) <= air.sigma.upper


def test_every_dataset_names_its_source_and_every_figure_its_uncertainty():
    for dataset in DATASETS:
        assert dataset.source.citation and dataset.title
        for measurement in dataset.measurements.values():
            assert measurement.source.citation
            if measurement.basis == "upper limit":
                assert measurement.value.lower > 0.0
            elif measurement.basis != "unknown":  # a historical statement has no sigma
                assert measurement.sigma.lower > 0.0


def test_the_engines_constants_are_the_figures_their_sources_print():
    found = find("GRAVITATION")
    assert G.value == found["G"].value.value
    assert EARTH_GM.value == found["Earth's GM"].value.value
    assert EARTH_GM.dimension == Dimension(length=3, time=-2)
    for constant, label in ((G, "G"), (EARTH_GM, "Earth's GM")):  # three sigma, as A0.40 asks
        record = found[label]
        sigma = record.sigma.value
        # A0.8: each stored end is the value's end -+ 3 sigma's upper end, rounded one step outward,
        # so the radius read from the ends is three sigma, plus the value's and sigma's own radii
        # (a figure computed from the record, as the TT-compatible GM, carries them) and one step
        excess = constant.radius - data.SIGMAS * sigma
        allowed = (
            record.value.radius + data.SIGMAS * record.sigma.radius
            + math.ulp(constant.value) + math.ulp(constant.radius)
        )  # fmt: skip
        assert -math.ulp(constant.radius) <= excess <= allowed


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


def test_a_prediction_beside_an_upper_limit_is_allowed_or_excluded():
    source = data.Source("J. C. Maxwell (ed.), The Electrical Researches of Henry Cavendish")
    bound = data.upper_limit("|delta|, Maxwell", "4.63e-5", "", DIMENSIONLESS, source)
    delta = decimal("0.02", DIMENSIONLESS)  # Cavendish's own bound, 1/50, taken as the law
    assert data.compare("Cavendish's delta", delta, bound).verdict == "excluded"
    assert data.compare("Coulomb's law", decimal("0", DIMENSIONLESS), bound).verdict == "allowed"

    class Shown:
        @staticmethod
        def evidence(scene):
            return [("Coulomb's law", decimal("0", DIMENSIONLESS), bound)]

    rows = readings.evidence(None, Shown)
    assert rows[0]["basis"] == "upper limit" and rows[0]["sigma"] is None
    with pytest.raises(ValueError, match="above zero"):
        data.upper_limit("no bound", "0", "", DIMENSIONLESS, source)


def test_a_table_printed_without_uncertainties_takes_sigma_from_its_scatter_labelled():
    # Coulomb's three trials of 1785: torsion against separation, beside the inverse square
    # read with the chord between the balls and the arm, cos(t/2) / sin^2(t/2), scale fitted.
    separations, torsions = (36.0, 18.0, 8.5), ("36", "144", "575.5")
    shape = [
        math.cos(math.radians(t / 2)) / math.sin(math.radians(t / 2)) ** 2 for t in separations
    ]
    scale = math.exp(sum(math.log(float(t) / f) for t, f in zip(torsions, shape)) / 3)
    model = [Quantity(scale * f, DIMENSIONLESS) for f in shape]
    source = data.Source("C.-A. Coulomb, Premier memoire (1785)")
    trials = data.scatter_estimated(["1", "2", "3"], torsions, DIMENSIONLESS,
                                    "the inverse square", model, 1, source)  # fmt: skip
    share = trials[2].sigma.value / trials[2].value.value
    assert 0.0724 < share < 0.0725 and trials[0].basis == "scatter about the inverse square"
    assert -1.16 < math.log(575.5 / model[2].value) / share < -1.14
    with pytest.raises(ValueError, match="no scatter"):
        data.scatter_estimated(["1"], ["36"], DIMENSIONLESS, "a law", model[:1], 1, source)


def test_a_figure_printed_without_an_uncertainty_decides_nothing():
    source = data.Source("a historical table")
    figure = data.stated("a reading", "45", DIMENSIONLESS, source)
    found = data.compare("a theory", decimal("44", DIMENSIONLESS), figure)
    assert found.verdict == "undecided" and found.separation is None
    with pytest.raises(ValueError, match="without an uncertainty"):
        figure.range


def test_a_model_error_combines_with_sigma_in_quadrature_before_the_verdict():
    """A truncated theory carries its model error m beside the measured sigma:
    sigma_c = sqrt(sigma^2 + m^2) (A0.40, DATA.md 'A model's own error')."""
    source = data.Source("a made-up apparatus", where="this test")
    reading = data.measured("a length", "10", "1", METRE, source)
    prediction = decimal("14", METRE)  # four sigma away
    bare = data.compare("leading order", prediction, reading)
    assert bare.verdict == "in tension" and 3.99 < bare.separation < 4.01
    assert bare.model_error is None and bare.combined is None
    leading = data.ModelError(decimal("1", METRE), "first omitted term", "the cut term of the series")
    combined = data.compare("leading order", prediction, reading, model_error=leading)
    assert combined.verdict == "agrees" and 2.82 < combined.separation < 2.84
    assert 1.41 < combined.combined.value < 1.42 and combined.model_error is leading
    assert combined.sigma is reading.sigma
    # the basis is one of the three, the size is a nonnegative quantity in the prediction's dimension
    with pytest.raises(ValueError, match="A0.40"):
        data.ModelError(decimal("1", METRE), "a hunch", "nobody")
    with pytest.raises(ValueError, match="A0.40"):
        data.ModelError(decimal("-1", METRE), "fit residual", "the fit")
    with pytest.raises(Exception):  # a time is no model error of a length
        data.compare("x", prediction, reading, model_error=data.ModelError(decimal("1", SECOND), "fit residual", "f"))
    # no sigma, no verdict, with or without a model error
    note = data.stated("a statement", "10", METRE, source)
    assert data.compare("x", prediction, note, model_error=leading).verdict == "undecided"


def test_an_evidence_entry_with_a_model_error_reads_sigma_m_and_the_combined_sigma():
    source = data.Source("a made-up apparatus", where="this test")
    reading = data.measured("a length", "10", "1", METRE, source)
    leading = data.ModelError(decimal("1", METRE), "sourced estimate", "a stated size")

    class Preset:
        evidence = staticmethod(lambda scene: [("leading order", decimal("14", METRE), reading, leading),
                                                ("exact", decimal("10", METRE), reading)])

    rows = readings.evidence(None, Preset)
    assert rows[0]["model error"]["value"] == 1.0 and rows[0]["model basis"] == "sourced estimate"
    assert 1.41 < rows[0]["combined sigma"]["value"] < 1.42 and rows[0]["verdict"] == "agrees"
    assert rows[1]["model error"] is None and rows[1]["combined sigma"] is None


def test_a_scene_that_carries_a_model_error_reads_one_row_and_run_preset_prints_it():
    """P16: Scene.carry_model_error and readings.model_errors; the row reaches the evidence."""
    from simulation.scene import Scene

    scene = Scene()
    assert readings.model_errors(scene) == []
    size = decimal("0.03", DIMENSIONLESS)
    carried = scene.carry_model_error(
        "conduction in a dilute gas", size, "sourced estimate", "Chapman and Enskog, first approximation"
    )
    assert isinstance(carried, data.ModelError) and carried.size is size
    (row,) = readings.model_errors(scene)
    assert row["label"] == "conduction in a dilute gas" and row["basis"] == "sourced estimate"
    assert row["size"]["value"] == 0.03 and row["source"].startswith("Chapman")
    scene.reset()  # a model error is the scene's declaration and no part of a run's state
    assert len(readings.model_errors(scene)) == 1
    scene.carry_model_error("conduction in a dilute gas", decimal("0.04", DIMENSIONLESS), "sourced estimate", "x")
    assert [r["size"]["value"] for r in readings.model_errors(scene)] == [0.04]  # one row per label
    with pytest.raises(ValueError, match="A0.40"):
        scene.carry_model_error("a hunch", size, "a hunch", "nobody")
    # the row's figure reaches an evidence row through P15
    reading = data.measured("kappa", "10", "1", DIMENSIONLESS, data.Source("a made-up apparatus"))
    found = data.compare("first approximation", decimal("14", DIMENSIONLESS), reading,
                         model_error=data.ModelError(decimal("1", DIMENSIONLESS), "sourced estimate", "s"))
    assert found.verdict == "agrees"
