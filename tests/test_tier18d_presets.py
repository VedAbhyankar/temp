"""Tier 18d's presets: GROWTH_BASE and JEANS_DECOUPLING are registered, each explainer's code builds the scene of its preset,
the explainers print the engine's own figures, and the decoupling is Planck's z_* (not Saha's tau = 1 redshift)."""

import re

import pytest

from mathematics.core import quantity
from physics.cosmology.recombination.optical_depth import OMEGA_M, OMEGA_M_SIGMA, OMEGA_R
from physics.cosmology.growth import growth, jeans
from simulation import presets
from simulation.observables import readings
from simulation.datasets.cosmology import PLANCK_Z_STAR
from simulation.presets.tier18d import TIER18D_PRESETS
from simulation.scene import Scene

SECTIONS = (
    "### The question",
    "### The calculator's answer",
    "### In the scene",
    "### Look",
    "### What it shows",
    "### Try",
    "### Build it yourself",
    "### Sources",
)
SUPERSCRIPT = dict(zip("0123456789-+", "⁰¹²³⁴⁵⁶⁷⁸⁹⁻⁺"))


def sci(x, digits=4):
    """A float as the explainers print it: mantissa × 10 with the exponent in superscript."""
    mantissa, exponent = f"{x:.{digits - 1}e}".split("e")
    return f"{mantissa} × 10{''.join(SUPERSCRIPT[c] for c in str(int(exponent)))}"


@pytest.mark.parametrize("preset", TIER18D_PRESETS, ids=lambda preset: preset.key)
def test_every_explainer_code_builds_the_same_scene_as_its_preset(preset):
    [code] = re.findall(r"```python\n(.*?)```", preset.explainer, re.DOTALL)
    built_by_hand = Scene()
    namespace = {"scene": built_by_hand, **{name: getattr(quantity, name) for name in quantity.__all__}}
    exec(code, namespace)
    built_by_preset = presets.load(preset)
    assert readings.snapshot(built_by_hand) == readings.snapshot(built_by_preset)


@pytest.mark.parametrize("preset", TIER18D_PRESETS, ids=lambda preset: preset.key)
def test_each_explainer_has_its_sections_in_order(preset):
    positions = [preset.explainer.find(section) for section in SECTIONS]
    assert all(p >= 0 for p in positions), preset.key
    assert positions == sorted(positions), preset.key


def test_the_two_are_registered_under_tier_eighteen_d():
    assert [p.key for p in TIER18D_PRESETS] == ["GROWTH_BASE", "JEANS_DECOUPLING"]
    assert all(p.tier == "18d" for p in TIER18D_PRESETS)


def test_the_growth_explainer_prints_the_engine_figures():
    text = next(p for p in TIER18D_PRESETS if p.key == "GROWTH_BASE").explainer
    d_half, _ = growth.growth_factor_with_error(0.5, OMEGA_M, Or=OMEGA_R)
    f_today, _ = growth.growth_rate_with_error(1.0, OMEGA_M, Or=OMEGA_R)
    approx_today = growth.linder_rate(1.0, OMEGA_M, Or=OMEGA_R)
    f_half, _ = growth.growth_rate_with_error(0.5, OMEGA_M, Or=OMEGA_R)
    assert f"D(0.5) = {d_half:.6f}" in text
    assert f"f(1) = {f_today:.6f}" in text
    assert f"Omega_m(1)^0.55 = {approx_today:.6f}" in text
    assert f"f = {f_half:.6f}" in text
    lo, _, hi = growth.growth_factor_range(0.5, OMEGA_M, OMEGA_M_SIGMA, Or=OMEGA_R)
    assert f"[{lo:.6f}, {hi:.6f}]" in text


def test_the_jeans_explainer_prints_the_engine_figures_and_ranges():
    text = next(p for p in TIER18D_PRESETS if p.key == "JEANS_DECOUPLING").explainer
    scales = jeans.decoupling_scales()
    assert sci(scales["c_s_before"], 5) in text
    assert f"{scales['c_s_after']:.1f} m/s" in text
    assert sci(scales["lambda_before"], 5) in text
    assert sci(scales["lambda_after"], 5) in text
    assert sci(scales["mass_after"], 5) in text
    lo, _, hi = jeans.decoupling_range("lambda_after")
    assert f"[{lo / 1e18:.4f}, {hi / 1e18:.4f}]" in text
    assert f"{jeans.saha_tau_one_sound_speed(jeans.Z_STAR[0]):.1f}" in text


def test_the_decoupling_is_planck_z_star_and_the_record_agrees_with_the_engine():
    assert jeans.Z_STAR[0] == PLANCK_Z_STAR.value.value == 1089.92
    assert jeans.Z_STAR[1] == PLANCK_Z_STAR.sigma.value == 0.25


def test_saha_tau_one_would_move_the_adiabatic_sound_speed_by_eight_percent_so_it_is_not_used():
    after = jeans.decoupling_scales()["c_s_after"]
    saha = jeans.saha_tau_one_sound_speed(jeans.Z_STAR[0])
    assert 0.07 < (after - saha) / after < 0.09


def test_the_decoupling_ranges_contain_their_centres_and_the_mass_is_pi_over_six_rho_lambda_cubed():
    for name in ("lambda_before", "lambda_after", "mass_before", "mass_after", "c_s_after"):
        low, centre, high = jeans.decoupling_range(name)
        assert low <= centre <= high, name
    scales = jeans.decoupling_scales()
    assert scales["mass_after"] == pytest.approx(3.141592653589793 / 6 * scales["rho_b"] * scales["lambda_after"] ** 3,
                                                 rel=1e-14)
