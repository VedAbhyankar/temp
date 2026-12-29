"""Tier 14e.3's presets: the three calculators of the Sun's pp chain, each built by public calls and run to its stop, with
an explainer whose sections are in order and whose code runs, and the numbers the explainers quote pinned here.

The readings come from physics/quantum/nuclei/solar.py (A14e.6, A14e.7); the measured fluxes from the record
simulation/datasets/solar_neutrinos.py, with their printed uncertainties and the quadrature totals the record states.
"""

import math
import re

import pytest

from physics.quantum.nuclei import solar
from simulation import presets
from simulation.observables import readings
from simulation.datasets.solar_neutrinos import SOLAR_NEUTRINOS
from simulation.presets import tier14e_solar as p

SECTIONS = ("### The question", "### The calculator's answer", "### In the scene",
            "### What it shows", "### Try", "### Build it yourself", "### Sources")  # fmt: skip


def run(key):
    scene = presets.load(presets.find_preset(key))
    scene.run()
    return scene


@pytest.mark.parametrize("preset", p.TIER14E_SOLAR_PRESETS, ids=lambda preset: preset.key)
def test_each_preset_runs_to_its_stop_with_one_body_at_rest(preset):
    scene = run(preset.key)
    assert scene.stopped
    (body,) = scene.objects()
    assert body.name == preset.focus


@pytest.mark.parametrize("preset", p.TIER14E_SOLAR_PRESETS, ids=lambda preset: preset.key)
def test_each_explainer_has_its_sections_in_order_and_its_code_runs(preset):
    positions = [preset.explainer.find(section) for section in SECTIONS]
    assert all(q >= 0 for q in positions) and positions == sorted(positions), preset.key
    [code] = re.findall(r"```python\n(.*?)```", preset.explainer, re.DOTALL)
    exec(compile(code, preset.key, "exec"), {})


def test_the_centre_is_the_gamow_peak_of_the_standard_model():
    r = p.centre_rates()
    assert r["E_G"] == pytest.approx(493.1, abs=0.05)
    assert r["E0"] == pytest.approx(6.087, abs=5e-4)
    assert r["width"] == pytest.approx(6.626, abs=5e-4)
    assert r["reactivity"] == pytest.approx(1.5947e-43, rel=1e-4)
    assert r["quadrature"] < 1e-12


def test_the_centre_ranges_are_the_s_factor_and_its_model_error():
    r = p.centre_rates()
    assert r["rel_s0"] == pytest.approx(0.00998, abs=1e-5)  # 0.04 / 4.01: one per cent
    assert r["rel_slope"] == pytest.approx(0.00067, abs=1e-5)  # 0.1 MeV⁻¹ moved alone
    assert r["model"] == pytest.approx(0.00688, abs=1e-5)  # the first omitted term, (S'/S)² E²
    assert r["erg_per_g_s"] == pytest.approx(10.754, abs=1e-3)
    assert r["erg_per_g_s"] * (1.0 - r["rel_s0"]) == pytest.approx(10.65, abs=0.01)
    assert r["erg_per_g_s"] * (1.0 + r["model"]) == pytest.approx(10.83, abs=0.01)


def test_the_zero_age_core_gives_less_than_the_suns_luminosity_by_the_quoted_factor():
    zero_age, centre = p.luminosity_readings()
    sun = solar.SOLAR_LUMINOSITY_W
    assert zero_age.value / sun == pytest.approx(0.4450, abs=1e-4)
    assert zero_age.photon_low / sun == pytest.approx(0.4310, abs=1e-4)
    assert zero_age.error / zero_age.value < 1e-12
    assert centre.value / sun == pytest.approx(1.8527, abs=1e-4)


def test_the_sweep_rises_steeply_and_the_sun_is_reached_between_the_two_ends():
    rows = p.luminosity_sweep()
    values = [value for _, value in rows]
    assert values == sorted(values)
    assert values[0] == pytest.approx(0.4450, abs=1e-4)
    assert values[1] == pytest.approx(0.6779, abs=1e-4)
    assert values[2] == pytest.approx(0.9838, abs=1e-4)
    assert values[3] == pytest.approx(1.3724, abs=1e-4)
    assert values[-1] == pytest.approx(1.8527, abs=1e-4)


def test_the_mean_molecular_weight_at_which_the_core_shines_at_the_suns_luminosity():
    rows = p.luminosity_sweep()
    (mu_low, low), (mu_high, high) = rows[2], rows[3]
    assert low < 1.0 < high
    assert mu_low < 0.7370 < mu_high  # the bisection's value, read in the explainer


def test_the_pp_flux_range_from_the_photon_power():  # A14e.7
    low, high = p.flux_range()
    assert low == pytest.approx(6.357e10, rel=1e-3)
    assert high == pytest.approx(6.563e10, rel=1e-3)


def test_the_measured_fluxes_are_the_records_with_their_quadrature_totals():
    rows = SOLAR_NEUTRINOS.measurements
    homestake = rows["Homestake chlorine rate, SNU"]
    assert homestake.value.value == pytest.approx(2.56e-36, rel=1e-9)
    assert homestake.sigma.value == pytest.approx(0.226e-36, rel=1e-3)  # sqrt(0.16² + 0.16²)
    cc = rows["SNO 8B charged-current flux, cm^-2 s^-1"]
    assert cc.value.value == pytest.approx(1.76e10, rel=1e-9)  # 1.76e6 cm⁻² s⁻¹ = 1.76e10 m⁻² s⁻¹
    assert cc.sigma.value == pytest.approx(0.103e10, rel=1e-3)  # sqrt(0.05² + 0.09²)
    nc = rows["SNO 8B neutral-current flux, cm^-2 s^-1"]
    assert nc.value.value == pytest.approx(5.09e10, rel=1e-9)
    assert nc.sigma.value == pytest.approx(0.62e10, rel=1e-2)  # symmetrised, labelled


def test_borexino_agrees_with_the_luminosity_constraint_with_the_other_branches_as_its_model_error():  # A14e.7
    borexino = SOLAR_NEUTRINOS.measurements["Borexino pp flux, cm^-2 s^-1"]
    assert borexino.value.value == pytest.approx(6.6e14, rel=1e-9)  # 6.6e10 cm⁻² s⁻¹ = 6.6e14 m⁻² s⁻¹
    assert borexino.sigma.value == pytest.approx(0.7e14, rel=1e-9)
    [(_, prediction, combined, model)] = p.flux_evidence(None)
    assert prediction.value == pytest.approx(6.46e14, rel=1e-3)
    assert combined.sigma.value == pytest.approx(0.7025e14, rel=2e-3)
    # the pep, 7Be, 8B, hep and CNO fluxes of Vinyoles et al. (2017), Table 6, B16-GS98: 0.5568e10 cm⁻² s⁻¹
    assert model.size.value == pytest.approx(0.5568e14, rel=1e-3) and model.basis == "sourced estimate"
    both = math.hypot(combined.sigma.value, model.size.value)
    separation = abs(prediction.value - borexino.value.value) / both
    assert separation == pytest.approx(0.157, abs=0.005)
    assert separation < 3.0  # agree: the standard 3-sigma rule of DATA.md


def test_the_pp_flux_preset_carries_the_borexino_row():
    rows = readings.evidence(run("PP_NEUTRINO_FLUX"), presets.find_preset("PP_NEUTRINO_FLUX"))
    assert len(rows) == 1 and rows[0]["verdict"] == "agrees", rows


def test_the_luminosity_range_is_rectangular_and_combined_in_quadrature():  # A14e.8
    low, high = p.flux_range()
    [(_, prediction, combined, _model)] = p.flux_evidence(None)
    rectangular = (high - low) * 1.0e4 / (2.0 * math.sqrt(3.0))  # m⁻² s⁻¹
    measured = SOLAR_NEUTRINOS.measurements["Borexino pp flux, cm^-2 s^-1"]
    assert prediction.value == pytest.approx(0.5 * (low + high) * 1.0e4, rel=1e-9)  # the midpoint
    assert rectangular == pytest.approx(5.96e12, rel=1e-2)  # the range as computed (its width is near 0.206e10)
    assert combined.sigma.value == pytest.approx(math.hypot(measured.sigma.value, rectangular), rel=1e-6)
