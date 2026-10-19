"""Tier 19's presets: SUN_AS_A_POLYTROPE and EDDINGTON_LIMIT. Both are calculator presets: the scene holds no moving body,
and each explainer's numbers are the engine's, checked here by recomputing them.
"""

import math

from engine.tier5_gravitation.units import G
from engine.tier19_stars.units import SOLAR_LUMINOSITY, SOLAR_MASS, SOLAR_RADIUS
from simulation import presets
from simulation.presets import tier19_stars as tier19
from engine.tier14d_statistics.saha import electron_density, neutral_fraction, saha_factor
from engine.tier19_stars.saha import balmer_n2_fraction, boltzmann_n2_share
from simulation.presets.tier19_stars import (
    balmer_peak_result,
    massive_eddington_luminosity,
    sun_eddington_luminosity,
    sun_structure,
)

SECTIONS = (
    "### The question",
    "### The calculator's answer",
    "### In the scene",
    "### What it shows",
    "### Try",
    "### Build it yourself",
    "### Sources",
)


def test_both_presets_are_registered_and_hold_one_body_at_rest():
    for key in ("SUN_AS_A_POLYTROPE", "EDDINGTON_LIMIT", "BALMER_PEAK"):
        preset = presets.find_preset(key)
        assert preset in tier19.TIER19_PRESETS
        assert preset.tier == 19
        scene = presets.load(preset)
        [body] = scene.objects()  # one body at rest, for the sandbox to show
        assert scene.reading(body.id).v.value == 0.0


def test_each_explainer_has_its_sections_in_order():
    for key in ("SUN_AS_A_POLYTROPE", "EDDINGTON_LIMIT", "BALMER_PEAK"):
        text = presets.find_preset(key).explainer
        positions = [text.index(section) for section in SECTIONS]
        assert positions == sorted(positions)


def test_the_uniform_ball_is_the_closed_form_and_its_density_ratio_is_one():
    uniform = sun_structure(0)
    assert uniform.density_ratio.value == 1.0 or math.isclose(uniform.density_ratio.value, 1.0, rel_tol=1e-12)
    closed = 3.0 * G.value * SOLAR_MASS**2 / (8.0 * math.pi * SOLAR_RADIUS**4)  # the uniform ball's central pressure
    assert math.isclose(uniform.central_pressure.value, closed, rel_tol=1e-12)


def test_the_polytrope_numbers_in_the_explainer_are_the_engine_s():
    text = presets.find_preset("SUN_AS_A_POLYTROPE").explainer
    uniform, n15, n3 = sun_structure(0), sun_structure(1.5), sun_structure(3)
    assert f"{uniform.central_temperature.value / 1e6:.2f} × 10⁶ K" in text  # 7.04
    assert f"{n15.central_temperature.value / 1e6:.2f} × 10⁶ K" in text  # 7.58
    assert f"{n3.central_temperature.value / 1e7:.3f} × 10⁷ K" in text  # 1.203
    centre = sun_structure(3, tier19.SUN_CENTRAL_MEAN_MOLECULAR_WEIGHT)
    assert f"{centre.central_temperature.value / 1e7:.3f} × 10⁷ K" in text  # 1.676, at today's central mu
    assert f"{n3.density_ratio.value:.2f}" in text  # 54.18
    assert f"{n15.density_ratio.value:.2f}" in text  # 5.99
    assert f"{n3.central_density.value / 1e4:.2f} × 10⁴ kg/m³" in text  # 7.64
    assert f"{n3.central_temperature.value / 1.5696e7:.3f}" in text  # 0.766 of the standard model's central temperature
    assert f"{n3.radiation_fraction * 1e4:.1f} × 10⁻⁴" in text  # 3.9, below A19.1's limit


def test_the_eddington_numbers_in_the_explainer_are_the_engine_s():
    text = presets.find_preset("EDDINGTON_LIMIT").explainer
    sun = sun_eddington_luminosity()
    massive = massive_eddington_luminosity()
    assert f"{sun.value / SOLAR_LUMINOSITY / 1e4:.2f} × 10⁴" in text  # 3.82
    assert f"{SOLAR_LUMINOSITY / sun.value * 1e5:.2f} × 10⁻⁵" in text  # 2.61
    assert f"{round(sun.value / SOLAR_LUMINOSITY, -2):,.0f}".replace(",", " ") in text  # 38 200
    assert f"{massive.value / SOLAR_LUMINOSITY / 1e6:.2f} × 10⁶" in text  # 3.82 for 100 solar masses
    assert f"{1e6 * SOLAR_LUMINOSITY / massive.value:.2f}" in text  # 0.26 of the limit
    assert f"{0.02 * (1 + tier19.SUN_HYDROGEN_FRACTION):.4f} m²/kg" in text  # kappa at X_init = 0.7077
    assert "illustrative" in text  # the 100 solar-mass luminosity is not sourced


def test_the_balmer_peak_numbers_in_the_explainer_are_the_engine_s():
    text = presets.find_preset("BALMER_PEAK").explainer
    peak, share = balmer_peak_result()
    assert f"{peak:.0f} K" in text  # 9870
    assert f"{share / 1e-6:.2f} × 10⁻⁶" in text  # 8.74: the share at the peak
    assert f"{neutral_fraction(peak, tier19.BALMER_TRIGGER_PRESSURE):.2f}" in text  # 0.35
    assert f"{boltzmann_n2_share(peak) / 1e-5:.2f} × 10⁻⁵" in text  # 2.48
    assert f"{boltzmann_n2_share(9000.0) / 1e-6:.2f} × 10⁻⁶" in text  # 7.78, Boltzmann alone at 9000 K
    assert f"{boltzmann_n2_share(11000.0) / 1e-5:.2f} × 10⁻⁵" in text  # 8.50, at 11000 K
    assert f"{boltzmann_n2_share(11000.0) / boltzmann_n2_share(9000.0):.1f}" in text  # 10.9
    assert f"{neutral_fraction(9000.0, 20.0):.2f}" in text and f"{neutral_fraction(11000.0, 20.0):.2f}" in text
    assert f"{balmer_n2_fraction(9000.0, 20.0) / 1e-6:.2f} × 10⁻⁶" in text  # 5.93
    assert f"{balmer_n2_fraction(11000.0, 20.0) / 1e-6:.2f} × 10⁻⁶" in text  # 6.32
    for pressure in (5.0, 10.0, 50.0):
        assert f"{tier19.balmer_peak(pressure, 4000.0, 11000.0, 10.0)[0]:.0f} K" in text
    assert f"{saha_factor(peak) / electron_density(peak, 20.0):.2f}" in text  # S / n_e = 1.84
    assert f"{saha_factor(peak) / 1e20:.2f} × 10²⁰" in text  # 2.70
    assert f"{electron_density(peak, 20.0) / 1e20:.2f} × 10²⁰" in text  # 1.47
    assert "illustrative" in text  # the electron pressure is not sourced


def test_the_explainer_quotes_payne_as_printed():
    text = presets.find_preset("BALMER_PEAK").explainer
    assert "The enormous abundance derived for these elements in the stellar atmosphere is almost certainly not real." in text
    assert "hydrogen 11, helium 8.3, silicon 4.8" in text
    assert "The intensity of the hydrogen lines is at a maximum in the neighborhood of Class A0." in text


def test_the_sun_s_figures_and_the_a0v_temperature_are_records_the_code_reads():
    from pathlib import Path

    from engine.tier19_stars import units
    from simulation.datasets import find

    sun = find("SUN")
    assert units.SOLAR_INITIAL_HELIUM == sun["initial helium fraction"].value.value
    assert units.SOLAR_INITIAL_METALS == sun["initial metal fraction"].value.value
    assert units.SOLAR_CENTRAL_HELIUM == sun["central helium fraction"].value.value
    assert units.SOLAR_CENTRAL_METALS == sun["central metal fraction"].value.value
    assert sun["central temperature"].value.value == 1.5696e7
    assert find("STELLAR_TYPES")["A0V effective temperature"].value.value == 9700.0
    notes = (Path(__file__).resolve().parents[1] / "docs/tier_notes/tier19.md").read_text(encoding="utf-8")
    assert "EEM_dwarf_UBVIJHK_colors_Teff_2026-10-17.txt" in notes

