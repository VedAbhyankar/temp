"""Tier 19's presets: SUN_AS_A_POLYTROPE and EDDINGTON_LIMIT. Both are calculator presets: the scene holds no moving body,
and each explainer's numbers are the engine's, checked here by recomputing them.
"""

import math

from engine.tier5_gravitation.units import G
from engine.tier19_stars.units import SOLAR_LUMINOSITY, SOLAR_MASS, SOLAR_RADIUS
from simulation import presets
from simulation.presets import tier19_stars as tier19
from simulation.presets.tier19_stars import massive_eddington_luminosity, sun_eddington_luminosity, sun_structure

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
    for key in ("SUN_AS_A_POLYTROPE", "EDDINGTON_LIMIT"):
        preset = presets.find_preset(key)
        assert preset in tier19.TIER19_PRESETS
        assert preset.tier == 19
        scene = presets.load(preset)
        [body] = scene.objects()  # one body at rest, for the sandbox to show
        assert scene.reading(body.id).v.value == 0.0


def test_each_explainer_has_its_sections_in_order():
    for key in ("SUN_AS_A_POLYTROPE", "EDDINGTON_LIMIT"):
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
