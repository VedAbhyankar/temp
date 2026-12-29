"""The sandbox's verdict labels follow the project's rule (docs/guides/data.md, simulation.data.compare):
within 3 sigma the theory agrees, beyond 5 sigma it disagrees, between them it is in tension, and each
separation names the sigma it is read in: the measured one alone, or the combined one where a model error is
carried (A0.40, item 72). The panel prints the engine's verdict and computes none of its own.

Run offscreen (QT_QPA_PLATFORM=offscreen); skipped where PySide6 is absent.
"""

import os
from types import SimpleNamespace

import pytest

os.environ.setdefault("QT_QPA_PLATFORM", "offscreen")
QtWidgets = pytest.importorskip("PySide6.QtWidgets")

from mathematics.core.quantity import DIMENSIONLESS, decimal  # noqa: E402
from simulation.epistemic import data  # noqa: E402
from simulation import presets
from simulation.observables import readings
from simulation.epistemic.data import measured  # noqa: E402
from simulation.datasets import find  # noqa: E402
from viz.controls.evidence_panel import EvidencePanel, separation_text  # noqa: E402


@pytest.fixture(scope="module")
def app():
    return QtWidgets.QApplication.instance() or QtWidgets.QApplication([])


@pytest.fixture
def panel(app):
    widget = EvidencePanel()
    yield widget
    widget.close()


def _measured_ten_plus_or_minus_one():
    return measured("a figure", "10", "1", DIMENSIONLESS, find("GRAVITATION")["G"].source)


def _rows_at(separations):
    """readings.evidence's rows for a measurement 10 +- 1 beside predictions the given sigmas away."""
    value = _measured_ten_plus_or_minus_one()
    preset = SimpleNamespace(
        evidence=lambda scene: [
            (f"prediction {s} sigma away", decimal(str(10.0 + s), DIMENSIONLESS), value)
            for s in separations
        ]
    )
    return readings.evidence(None, preset)


def test_two_sigma_agrees_four_sigma_is_in_tension_and_six_sigma_disagrees(panel):
    found = _rows_at([2.0, 4.0, 6.0])
    assert [row["verdict"] for row in found] == ["agrees", "in tension", "disagrees"]
    panel.refresh(found)
    assert panel.verdicts() == ["agrees", "in tension", "disagrees"]
    shown = panel.rows()
    assert [row[6] for row in shown] == ["agrees", "in tension", "disagrees"]
    assert [row[4] for row in shown] == ["2σ (measured σ)", "4σ (measured σ)", "6σ (measured σ)"]


def test_the_edges_are_the_engines_own_three_sigma_agrees_and_five_sigma_is_in_tension(panel):
    found = _rows_at([3.0, 5.0])
    assert [row["verdict"] for row in found] == ["agrees", "in tension"]
    panel.refresh(found)
    assert panel.verdicts() == ["agrees", "in tension"]


def test_a_model_error_is_named_as_the_combined_sigma(panel):
    model = data.ModelError(decimal("3", DIMENSIONLESS), "first omitted term", "a test")
    value = _measured_ten_plus_or_minus_one()
    preset = SimpleNamespace(
        evidence=lambda scene: [("with a model error", decimal("16", DIMENSIONLESS), value, model)]
    )
    found = readings.evidence(None, preset)
    # combined sigma sqrt(1 + 9) = 3.162; separation 6 / 3.162 = 1.897: agrees, read in the combined sigma
    assert found[0]["combined sigma"]["value"] == pytest.approx(10 ** 0.5, rel=1e-12)
    assert found[0]["separation"] == pytest.approx(6.0 / 10 ** 0.5, rel=1e-12)
    assert found[0]["verdict"] == "agrees"
    assert separation_text(found[0]).endswith("(combined σ 3.16)")
    panel.refresh(found)
    assert panel.verdicts() == ["agrees"]


def test_the_folio_116v_sliding_row_reads_its_model_error_in_combined_sigma(panel):
    preset = next(p for p in presets.ALL if p.key == "GALILEOS_FOLIO_116V_FLIGHTS")
    found = readings.evidence(presets.load(preset), preset)
    sliding = found[0]
    assert sliding["sigma"]["value"] == pytest.approx(21.1227, rel=1e-4)
    assert sliding["model basis"] == "first omitted term"
    assert sliding["model error"]["value"] == pytest.approx(281.802, rel=1e-4)
    assert sliding["combined sigma"]["value"] == pytest.approx(282.593, rel=1e-4)
    assert sliding["separation"] == pytest.approx(1.132, rel=1e-3)
    assert sliding["verdict"] == "agrees"
    panel.refresh(found)
    assert panel.rows()[0][4] == "1.13σ (combined σ 283)"  # three significant figures, as the panel prints
    assert panel.rows()[0][6] == "agrees"


def test_the_folio_107v_power_row_is_in_tension_not_agreed(panel):
    preset = next(p for p in presets.ALL if p.key == "GALILEOS_FOLIO_107V")
    found = readings.evidence(presets.load(preset), preset)
    power = [row for row in found if "the power of the time" in row["label"]]
    assert [row["verdict"] for row in power] == ["in tension", "disagrees"]
    assert power[0]["separation"] == pytest.approx(3.876, rel=1e-3)
    assert power[0]["sigma"]["value"] == pytest.approx(0.0036477, rel=1e-3)
    panel.refresh(power)
    assert panel.rows()[0][4] == "3.88σ (measured σ)"
    assert panel.rows()[0][6] == "in tension"
