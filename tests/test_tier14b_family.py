"""Tier 14b's preset family: BALMER_LINES, BALMER_1885, HYDROGEN_LEVELS_IN_N, MERCURY_1S and MUONIC_HYDROGEN. All five are
calculator presets: the scene holds one body at rest, and each explainer's numbers are the engine's, checked here by
recomputing them.
"""

from physics.quantum.atom import balmer
from simulation import presets
from simulation.presets import tier14b

KEYS = ("BALMER_LINES", "BALMER_1885", "HYDROGEN_LEVELS_IN_N", "MERCURY_1S", "MUONIC_HYDROGEN")
SECTIONS = ("### The question", "### The calculator's answer", "### In the scene", "### What it shows",
            "### Build it yourself")  # fmt: skip


def test_all_five_are_registered_and_hold_one_body_at_rest():
    for key in KEYS:
        preset = presets.find_preset(key)
        assert preset in tier14b.TIER14B_PRESETS
        assert preset.tier == "14b"
        scene = presets.load(preset)
        [body] = scene.objects()  # one body at rest, for the sandbox to show
        assert scene.reading(body.id).v.value == 0.0
        for section in SECTIONS:
            assert section in preset.explainer


def test_the_balmer_residuals_lie_inside_the_fine_structure_bound():
    for row in tier14b.lines():
        assert balmer.within_fine_structure(row["residual_cm"]), row["name"]
        assert abs(row["residual_cm"]) < 0.25  # the explainer's figure: 0.13 to 0.22 cm^-1


def test_the_levels_are_minus_one_half_over_n_squared_within_the_declared_error():
    levels = tier14b.levels()
    for n, eigen in levels.items():
        assert abs(eigen.value + 1.0 / (2.0 * n * n)) <= eigen.error + 1e-15, n


def test_the_mercury_binding_ratio_is_the_engine_s_and_the_explainer_quotes_it():
    dirac, schrodinger = tier14b.binding_cm(tier14b.MERCURY_Z)
    assert abs(dirac / schrodinger - 1.1038) < 1e-4
    text = presets.find_preset("MERCURY_1S").explainer
    assert "1.1038" in text and "96 115.8 eV" in text


def test_the_muonic_h_alpha_is_the_electron_line_over_the_reduced_mass_ratio():
    ratio = tier14b.reduced_mass_in_electron_masses(tier14b.muon_to_electron_mass_ratio()) / balmer.reduced_mass_ratio()
    assert abs(tier14b.electron_h_alpha_vacuum_nm() / tier14b.muonic_h_alpha_nm() - ratio) < 1e-9
    assert abs(tier14b.muonic_h_alpha_nm() - 3.5305) < 1e-4
    assert "3.53051 nm" in presets.find_preset("MUONIC_HYDROGEN").explainer or "3.5305" in presets.find_preset(
        "MUONIC_HYDROGEN").explainer  # fmt: skip


def test_balmers_constant_is_four_over_the_rydberg_within_two_hundredths_of_a_per_cent():
    rydberg_in_air = 4.0 / balmer.rydberg_reduced() * 1e9 / balmer.air_index(
        balmer.rydberg_reduced() * (1.0 / 4.0 - 1.0 / 9.0))  # nm, b in air with the reduced mass
    assert abs(rydberg_in_air - tier14b.balmer_constant_nm()) / tier14b.balmer_constant_nm() < 2e-4


def test_the_balmer_prediction_agrees_once_angstrom_s_scale_is_allowed_for():
    from simulation.epistemic.data import compare
    rows = tier14b.balmer_1885_evidence(None)
    for row in rows:
        model = row[3] if len(row) > 3 else None
        assert compare(row[0], row[1], row[2], model).verdict == "agrees", row[0]
    _, prediction, measurement = rows[0][0], rows[0][1], rows[0][2]
    difference = abs(prediction.value - measurement.value.value)
    nominal = difference / measurement.sigma.value
    assert 23.0 < nominal < 24.0  # the nominal figure, against NIST's line alone
    combined = difference / (prediction.radius ** 2 + measurement.sigma.value ** 2) ** 0.5
    assert 0.8 < combined < 0.9  # the explainer's 0.83 standard uncertainties
