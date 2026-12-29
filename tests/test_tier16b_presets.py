"""Tier 16b's presets: HYDROGEN_FINE_STRUCTURE, HYDROGEN_RESIDUAL_BUDGET and LAMB_SHIFT_RESIDUAL.

All three are calculator presets: each scene holds one body at rest, and each explainer's numbers are the engine's,
checked here by recomputing them. The evidence rows are graded by simulation.data.compare (A0.40).
"""

from physics.quantum.fine_structure import constants as nist
from simulation.datasets import hydrogen_lines as asd
from physics.quantum.fine_structure import dirac
from physics.quantum.fine_structure import fine_structure as fs
from simulation import presets
from simulation.observables import readings
from simulation.presets import tier16b_fine_structure as tier16b

KEYS = ("HYDROGEN_FINE_STRUCTURE", "HYDROGEN_RESIDUAL_BUDGET", "LAMB_SHIFT_RESIDUAL")
SECTIONS = (
    "### The question",
    "### The calculator's answer",
    "### In the scene",
    "### What it shows",
    "### Try",
    "### Build it yourself",
    "### Sources",
)


def spaced(value, digits=3):
    """A figure as the explainers print it: a thousands space, no comma, the digits given."""
    return f"{value:,.{digits}f}".replace(",", " ")


def minus(text):
    """The explainers print a negative figure with the Unicode minus sign."""
    return text.replace("-", "−")


def test_the_three_are_registered_and_hold_one_body_at_rest():
    for key in KEYS:
        preset = presets.find_preset(key)
        assert preset in tier16b.TIER16B_PRESETS
        assert preset.tier == "16b"
        scene = presets.load(preset)
        [body] = scene.objects()  # one body at rest, for the sandbox to show
        assert scene.reading(body.id).v.value == 0.0


def test_each_explainer_has_its_sections_in_order():
    for key in KEYS:
        text = presets.find_preset(key).explainer
        positions = [text.index(section) for section in SECTIONS]
        assert positions == sorted(positions), key


def test_the_n_2_splittings_in_the_fine_structure_explainer_are_the_engine_s():
    text = presets.find_preset("HYDROGEN_FINE_STRUCTURE").explainer
    mc2 = fs.reduced_mass_rest_cm()
    dirac_cm = dirac.splitting_3_2_minus_1_2(mc2, n=2)
    plus_cm = dirac_cm + fs.anomaly_splitting_cm()
    leading_cm = mc2 * nist.ALPHA**4 / 32  # mu c^2 alpha^4 / 32, the leading term
    assert f"{dirac_cm:.7f} cm⁻¹" in text  # 0.3650421
    assert f"{plus_cm:.7f} cm⁻¹" in text  # 0.3658878
    assert f"{asd.NIST_SPLITTING_CM:.7f} cm⁻¹" in text  # 0.3658881
    assert f"{leading_cm:.7f} cm⁻¹" in text  # 0.3650300
    assert f"{spaced(tier16b.hertz(dirac_cm) / 1e6)} MHz" in text  # 10 943.688
    assert f"{spaced(tier16b.hertz(plus_cm) / 1e6)} MHz" in text  # 10 969.041
    assert f"{spaced(tier16b.hertz(asd.NIST_SPLITTING_CM) / 1e6)} MHz" in text  # 10 969.049


def test_the_n_3_splittings_and_the_anomaly_scaling_are_the_engine_s():
    text = presets.find_preset("HYDROGEN_FINE_STRUCTURE").explainer
    mc2 = fs.reduced_mass_rest_cm()
    dirac3 = dirac.splitting_3_2_minus_1_2(mc2, n=3)
    anomaly2 = fs.anomaly_splitting_cm(n=2)
    anomaly3 = fs.anomaly_splitting_cm(n=3)
    assert abs(anomaly3 - anomaly2 * 8 / 27) < 1e-15  # the 1/n^3 scaling of <1/r^3>
    assert f"{dirac3:.7f} cm⁻¹" in text  # 0.1081608
    assert f"{asd.LEVEL_3P32_CM - asd.LEVEL_3P12_CM:.7f} cm⁻¹" in text  # 0.1084110
    assert f"{tier16b.hertz(dirac3) / 1e6:.3f} MHz" in text  # 3242.578
    assert f"{tier16b.hertz(dirac3 + anomaly3) / 1e6:.3f} MHz" in text  # 3250.090
    assert f"{tier16b.hertz(anomaly3) / 1e6:.3f} MHz" in text  # 7.512


def test_the_levels_table_is_the_engine_s_and_the_offsets_are_nearly_one_common_shift():
    text = presets.find_preset("HYDROGEN_FINE_STRUCTURE").explainer
    mc2 = fs.reduced_mass_rest_cm()
    ground = dirac.energy_above_rest(1, 0.5, mc2)
    p12 = dirac.energy_above_rest(2, 0.5, mc2) - ground
    p32 = dirac.energy_above_rest(2, 1.5, mc2) - ground
    assert f"{p12:.4f}" in text  # 82259.1914
    assert f"{p32:.4f}" in text  # 82259.5565
    assert minus(f"{asd.LEVEL_2P32_CM - p32:.4f}") in text  # −0.2715
    assert minus(f"{asd.LEVEL_2P12_CM - p12:.4f}") in text  # −0.2723
    assert minus(f"-{mc2 * nist.ALPHA**4 / 8:.2f} cm⁻¹") in text  # −1.46, the ground state's shift


def test_the_residual_budget_lines_are_the_engine_s():
    text = presets.find_preset("HYDROGEN_RESIDUAL_BUDGET").explainer
    mc2 = fs.reduced_mass_rest_cm()
    dirac_cm = dirac.splitting_3_2_minus_1_2(mc2, n=2)
    sigma_hz = tier16b.hertz(asd.NIST_SPLITTING_SIGMA_CM)
    residual_hz = tier16b.hertz(dirac_cm - asd.NIST_SPLITTING_CM)
    after_hz = tier16b.hertz(fs.residual_after_anomaly_cm(asd.NIST_SPLITTING_CM))
    anomaly_hz = tier16b.hertz(fs.anomaly_splitting_cm())
    assert minus(f"-{spaced(abs(residual_hz) / 1e6)} MHz") in text  # −25.361 MHz
    assert minus(f"-{abs(residual_hz) / sigma_hz:.0f} σ") in text  # −1692 σ
    assert f"+{spaced(anomaly_hz / 1e6)} MHz" in text  # +25.353 MHz
    assert minus(f"-{abs(after_hz) / 1e3:.1f} kHz") in text  # −7.9 kHz
    assert minus(f"-{abs(after_hz) / sigma_hz:.2f} σ") in text  # −0.53 σ
    assert f"{fs.recoil_scale_cm():.4e}".replace("e-06", " × 10⁻⁶") in text  # 3.4665 × 10⁻⁶
    assert f"{tier16b.hertz(fs.recoil_scale_cm()) / 1e3:.0f} kHz" in text  # 104 kHz
    assert f"{tier16b.hertz(fs.qed_scale_cm()) / 1e3:.0f} kHz" in text  # 17 kHz


def test_the_lamb_shift_figures_in_its_explainer_are_the_engine_s():
    text = presets.find_preset("LAMB_SHIFT_RESIDUAL").explainer
    shift_cm = asd.LEVEL_2S12_CM - asd.LEVEL_2P12_CM
    asd_mhz = tier16b.hertz(shift_cm) / 1e6
    assert f"{shift_cm:.7f} cm⁻¹" in text  # 0.0352860
    assert f"{fs.lamb_residual_mhz(asd.LAMB_SHIFT_MHZ):.3f} MHz" in text  # 1057.845
    assert f"{asd_mhz:.3f} MHz" in text  # 1057.847
    assert f"{spaced(fs.lamb_residual_sigma(asd.LAMB_SHIFT_MHZ, asd.LAMB_SHIFT_SIGMA_MHZ), 0)} standard uncertainties" in text  # 117 538
    assert f"{(asd_mhz - asd.LAMB_SHIFT_MHZ) / asd.LAMB_SHIFT_SIGMA_MHZ:.2f} standard uncertainties" in text  # 0.24


def test_the_fine_structure_evidence_verdicts_are_the_budget_s():
    preset = presets.find_preset("HYDROGEN_FINE_STRUCTURE")
    rows = readings.evidence(presets.load(preset), preset)
    assert [row["verdict"] for row in rows] == [
        "disagrees",  # Schrodinger, n = 2
        "disagrees",  # Dirac, n = 2
        "agrees",  # Dirac plus a_e, n = 2
        "undecided",  # Dirac, n = 3: no printed uncertainty
        "undecided",  # Dirac plus a_e, n = 3
    ]


def test_the_budget_evidence_verdicts_and_separations_are_the_budget_s():
    preset = presets.find_preset("HYDROGEN_RESIDUAL_BUDGET")
    rows = readings.evidence(presets.load(preset), preset)
    assert [row["verdict"] for row in rows] == ["disagrees", "disagrees", "agrees"]
    assert abs(rows[1]["separation"] - 1691.9) < 0.1  # Dirac, in standard uncertainties
    assert abs(rows[2]["separation"] - 0.528) < 0.001  # Dirac plus a_e


def test_the_lamb_evidence_disagrees_with_dirac_far_beyond_the_discovery_bound():
    preset = presets.find_preset("LAMB_SHIFT_RESIDUAL")
    rows = readings.evidence(presets.load(preset), preset)
    assert [row["verdict"] for row in rows] == ["disagrees", "disagrees"]
    assert all(row["separation"] > 1e4 for row in rows)
