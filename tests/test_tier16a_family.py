"""Tier 16a's preset family: ZITTERBEWEGUNG, KLEIN_STEP_1929, KLEIN_STEP_SWEEP, KLEIN_GORDON_LATTICE and MUON_ZITTERBEWEGUNG.
All five are calculator presets: the scene holds one body at rest, and each explainer's numbers are the engine's, checked here
by recomputing them. The Klein step's run is checked by tests/test_tier16a_klein.py; this module checks the closed forms.
"""

import math

from engine.tier14a_waves_of_matter.constants import HBAR
from engine.tier11a_charge.units import SPEED_OF_LIGHT
from engine.tier14a_waves_of_matter.constants import ELECTRON_MASS
from simulation import presets
from simulation.presets import tier16a

KEYS = ("ZITTERBEWEGUNG", "KLEIN_STEP_1929", "KLEIN_STEP_SWEEP", "KLEIN_GORDON_LATTICE", "MUON_ZITTERBEWEGUNG")
SECTIONS = ("### The question", "### The calculator's answer", "### In the scene", "### What it shows",
            "### Build it yourself")  # fmt: skip


def test_all_five_are_registered_and_hold_one_body_at_rest():
    for key in KEYS:
        preset = presets.find_preset(key)
        assert preset in tier16a.TIER16A_PRESETS
        assert preset.tier == "16a"
        scene = presets.load(preset)
        [body] = scene.objects()  # one body at rest, for the sandbox to show
        assert scene.reading(body.id).v.value == 0.0
        for section in SECTIONS:
            assert section in preset.explainer


def test_the_zitterbewegung_run_has_the_frequency_and_amplitude_the_explainer_quotes():
    run = tier16a.zitterbewegung_run()
    assert abs(run["frequency"] - 2.0) < 0.01  # two mc^2 / hbar, within the test's 1 per cent
    assert abs(run["amplitude"] - 0.4789) < 1e-3  # the explainer's 0.4789 hbar / mc
    assert run["positive_amplitude"] < 1e-9  # the positive-energy packet does not tremble
    text = presets.find_preset("ZITTERBEWEGUNG").explainer
    assert "2.00645" in text and "0.4789" in text


def test_the_zitterbewegung_closed_forms_are_the_explainer_s():
    assert abs(tier16a.zitterbewegung_frequency() - 1.55269e21) / 1.55269e21 < 1e-5
    assert abs(tier16a.zitterbewegung_amplitude() - 1.93080e-13) / 1.93080e-13 < 1e-5
    # the amplitude is half the reduced Compton wavelength hbar / m c
    compton = HBAR.value / (ELECTRON_MASS.value * SPEED_OF_LIGHT.value)
    assert math.isclose(tier16a.zitterbewegung_amplitude(), compton / 2.0, rel_tol=1e-12)


def test_the_klein_reflection_is_the_closed_form_at_the_explainer_s_heights():
    assert math.isclose(tier16a.klein_reflection(6.0), 0.14590, abs_tol=1e-5)
    assert math.isclose(tier16a.klein_transmission(6.0), 0.85410, abs_tol=1e-5)
    assert math.isclose(tier16a.klein_limit(), 0.07180, abs_tol=1e-5)
    assert math.isclose(tier16a.klein_reflection(4.0), 0.25, rel_tol=1e-12)  # kappa = 3


def test_the_klein_sweep_falls_from_the_threshold_to_its_limit():
    values = [tier16a.klein_reflection(h) for h in tier16a.KLEIN_HEIGHTS]
    assert values == sorted(values, reverse=True)  # falls as the step grows
    assert values[-1] > tier16a.klein_limit()  # and stops above the limit


def test_the_lattice_ratios_are_the_explainer_s():
    expected = {0.2: 0.99622, 1.0: 0.90389, 2.0: 0.59554, 3.0: 0.08160}
    for kdx, ratio in expected.items():
        assert abs(tier16a.lattice_ratio(kdx) - ratio) < 2e-5, kdx


def test_the_muon_is_the_electron_with_the_mass_ratio_on_both_scales():
    ratio = tier16a.MUON_MASS / ELECTRON_MASS.value
    frequency, amplitude = tier16a.muonic_zitterbewegung()
    assert math.isclose(frequency / tier16a.zitterbewegung_frequency(), ratio, rel_tol=1e-12)
    assert math.isclose(tier16a.zitterbewegung_amplitude() / amplitude, ratio, rel_tol=1e-12)
    assert abs(amplitude - 9.33797e-16) / 9.33797e-16 < 1e-5
