"""Tier 14a's preset family: FREE_PACKET_SPREADS, DAVISSON_GERMER_1927, ELECTRON_IN_A_BOX, BASEBALL_WAVELENGTH and
PROTON_MASS_ELECTRON. All five are calculator presets: the scene holds one body at rest, and each explainer's numbers
are the runs' and the closed forms', checked here by recomputing them.
"""

from simulation import presets
from simulation.mechanics import wave_runs
from simulation.presets import tier14a

KEYS = ("FREE_PACKET_SPREADS", "DAVISSON_GERMER_1927", "ELECTRON_IN_A_BOX", "BASEBALL_WAVELENGTH",
        "PROTON_MASS_ELECTRON")  # fmt: skip
SECTIONS = ("### The question", "### The calculator's answer", "### In the scene", "### What it shows",
            "### Build it yourself")  # fmt: skip


def test_all_five_are_registered_and_hold_one_body_at_rest():
    for key in KEYS:
        preset = presets.find_preset(key)
        assert preset in tier14a.TIER14A_PRESETS
        assert preset.tier == "14a"
        scene = presets.load(preset)
        [body] = scene.objects()  # one body at rest, for the sandbox to show
        assert scene.reading(body.id).v.value == 0.0
        for section in SECTIONS:
            assert section in preset.explainer


def test_the_packet_run_agrees_with_the_closed_form_within_its_declared_error():
    rows = wave_runs.free_packet()["rows"]
    for row in rows:  # each checkpoint: Richardson's extrapolation against sqrt(1 + (t / t_s)^2) sigma_0
        assert row["agrees"]
        assert abs(row["extrapolated"] - row["closed"]) <= row["declared_error"] + 1e-30


def test_the_davisson_comparisons_agree_and_the_explainer_quotes_them():
    verdicts = [c.verdict for c in wave_runs.davisson_germer_1927().values()]
    assert verdicts == ["agrees", "agrees", "agrees"]
    text = presets.find_preset("DAVISSON_GERMER_1927").explainer
    assert "50.92 degrees" in text and "0.40 sigma" in text and "0.45 sigma" in text


def test_the_box_levels_scale_as_one_over_the_width_squared():
    one = {row["n"]: row["extrapolated"] for row in wave_runs.box_levels(length=1e-9)}
    half = {row["n"]: row["extrapolated"] for row in wave_runs.box_levels(length=0.5e-9)}
    for n in (1, 2, 3):
        assert abs(half[n] / one[n] - 4.0) < 1e-5  # E_n = n^2 pi^2 hbar^2 / 2 m L^2


def test_the_proton_mass_first_order_is_the_engine_s():
    assert abs(tier14a.first_order_degrees() - 50.9192) < 1e-3
    assert abs(tier14a.first_order_degrees(tier14a.PROTON_MASS) - 1.038) < 1e-3
    assert "1.038 degrees" in presets.find_preset("PROTON_MASS_ELECTRON").explainer
