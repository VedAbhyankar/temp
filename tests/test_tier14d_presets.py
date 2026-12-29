"""Tier 14d's presets: BLACK_BODY_FIRAS and SIRIUS_B_DEGENERATE. Both are calculator presets: the scene holds no
body, and each explainer's numbers are the engine's, checked here by recomputing them.
"""

import re
from pathlib import Path

from mathematics.core import quantity
from physics.electromagnetism.charge.units import ELECTRON_MASS, SPEED_OF_LIGHT
from physics.thermodynamics.units import BOLTZMANN, KELVIN
from physics.quantum.statistics.fermions import (
    chandrasekhar_mass,
    classical_pressure,
    degeneracy_pressure_nonrelativistic,
    fermi_pressure_by_quadrature,
    fermi_momentum,
    nonrelativistic_polytrope_radius,
    virial_mean_pressure,
)
from physics.quantum.statistics.lane_emden import solve_lane_emden
from physics.quantum.statistics.photons import (
    peak_frequency,
    photon_energy_density,
    planck_density,
    radiation_constant,
    rayleigh_jeans_density,
)
from physics.quantum.statistics.units import SOLAR_MASS, SOLAR_RADIUS
from simulation import presets
from simulation.observables import readings
from simulation.presets import tier14d_statistics as tier14d
from simulation.datasets import find

ROOT = Path(__file__).resolve().parents[1]
SECTIONS = (
    "### The question",
    "### The calculator's answer",
    "### In the scene",
    "### What it shows",
    "### Try",
    "### Build it yourself",
    "### Sources",
)
FIRAS_T = tier14d.FIRAS_TEMPERATURE


def test_both_presets_are_registered_and_hold_one_body_at_rest():
    for key in ("BLACK_BODY_FIRAS", "SIRIUS_B_DEGENERATE"):
        preset = presets.find_preset(key)
        assert preset in tier14d.TIER14D_PRESETS
        assert preset.tier == "14d"
        scene = presets.load(preset)
        [body] = scene.objects()  # one body at rest, for the sandbox to show
        assert scene.reading(body.id).v.value == 0.0


def test_the_firas_peak_range_and_energy_density_are_the_engine_s_in_the_explainer():
    text = presets.find_preset("BLACK_BODY_FIRAS").explainer
    nu = peak_frequency(FIRAS_T)
    assert f"{nu.value / 1e9:.3f} GHz" in text  # 160.229
    assert f"{nu.lower / 1e9:.3f} to {nu.upper / 1e9:.3f} GHz" in text  # 160.128 to 160.329
    energy = photon_energy_density(FIRAS_T)
    assert f"{energy.value / 1e-14:.4f}" in text  # 4.1747
    assert f"{energy.lower / 1e-14:.4f} to {energy.upper / 1e-14:.4f}" in text  # 4.1642 to 4.1852
    assert f"{radiation_constant().value / 1e-16:.4f}" in text  # 7.5657


def test_the_firas_ratios_of_the_classical_line_to_planck_are_the_engine_s():
    text = presets.find_preset("BLACK_BODY_FIRAS").explainer
    t = FIRAS_T.value
    nu_peak = peak_frequency(FIRAS_T).value
    at_peak = rayleigh_jeans_density(nu_peak, t) / planck_density(nu_peak, t)
    at_10_ghz = rayleigh_jeans_density(1e10, t) / planck_density(1e10, t)
    at_1_thz = rayleigh_jeans_density(1e12, t) / planck_density(1e12, t)
    assert f"{at_peak:.2f} times" in text  # 5.60
    assert f"{at_10_ghz:.3f} times" in text  # 1.093
    assert f"{at_1_thz / 1e6:.1f} × 10⁶" in text  # 2.5
    slope = peak_frequency(FIRAS_T).value / t  # Hz per kelvin: 2.821439 k / h
    assert f"{slope / 1e9:.2f} GHz for each kelvin" in text  # 58.79
    assert f"{3 * slope / 1e9:.0f} GHz" in text  # 176 at 3 K
    assert BOLTZMANN.value > 0 and KELVIN is not None


def test_the_sirius_b_pressures_and_densities_in_the_explainer_are_the_engine_s():
    text = presets.find_preset("SIRIUS_B_DEGENERATE").explainer
    ne = tier14d.electron_density()
    need = virial_mean_pressure(tier14d.sirius_b_mass(), tier14d.sirius_b_radius())
    classical = classical_pressure(ne, 1e7)
    degenerate = degeneracy_pressure_nonrelativistic(ne)
    assert f"{tier14d.mean_density() / 1e9:.2f} × 10⁹ kg/m³" in text  # 2.70
    assert f"{ne / 1e35:.2f} × 10³⁵" in text  # 8.14
    assert f"{need / 1e22:.2f} × 10²² Pa" in text  # 1.30
    assert f"{classical / 1e20:.2f} × 10²⁰ Pa" in text  # 1.12
    assert f"{need / classical:.0f} times too small" in text  # 115
    assert f"{need / (ne * BOLTZMANN.value) / 1e9:.2f} × 10⁹ K" in text  # 1.15
    assert f"{degenerate / 1e22:.2f} × 10²² Pa" in text  # 1.66
    # the exact pressure, P(x) by Simpson's rule: the non-relativistic one is beyond its expansion at x = 1.12
    exact = fermi_pressure_by_quadrature(ne)
    assert f"{exact / 1e22:.3f} × 10²² Pa, {exact / need:.3f} of the" in text  # 1.216, 0.938
    assert f"{fermi_momentum(ne) / (ELECTRON_MASS.value * SPEED_OF_LIGHT.value):.2f} m_e c" in text  # 1.12


def test_the_sirius_b_limit_omega_and_radii_in_the_explainer_are_the_engine_s():
    text = presets.find_preset("SIRIUS_B_DEGENERATE").explainer
    xi_1, omega, _ = solve_lane_emden(3.0)
    limit = chandrasekhar_mass(2.0) / SOLAR_MASS
    mass = tier14d.sirius_b_mass() / SOLAR_MASS
    assert f"{omega:.6f}" in text  # 2.018236
    assert f"{limit:.3f} solar masses" in text  # 1.456
    assert f"{mass / limit:.3f} of the limit" in text  # 0.699
    assert f"{(limit - mass) / 0.011:.1f} σ below it" in text  # 39.8
    radius_nr = nonrelativistic_polytrope_radius(tier14d.sirius_b_mass(), 2.0) / SOLAR_RADIUS
    assert f"{radius_nr:.6f} solar radii" in text  # 0.012687
    assert f"{radius_nr / 0.008098:.3f} times" in text  # 1.567
    assert "σ away" not in text  # no verdict where the expansion has broken down (DATA.md, audit D4)
    assert abs(xi_1 - 6.89685) < 2e-5


def test_the_non_relativistic_radius_gives_no_verdict_where_its_expansion_has_broken_down():
    # p_F = 1.12 m_e c at the mean density: the series in x^2 converges for x < 1 only (audit D4, section 4.1)
    preset = presets.find_preset("SIRIUS_B_DEGENERATE")
    assert readings.evidence(presets.load(preset), preset) == []


def test_the_explainers_have_their_sections_in_order_and_no_look():
    for key in ("BLACK_BODY_FIRAS", "SIRIUS_B_DEGENERATE"):
        text = presets.find_preset(key).explainer
        positions = [text.find(section) for section in SECTIONS]
        assert all(p >= 0 for p in positions), key
        assert positions == sorted(positions), key
        assert "### Look" not in text


def test_the_explainers_code_builds_the_preset_it_explains():
    for key in ("BLACK_BODY_FIRAS", "SIRIUS_B_DEGENERATE"):
        preset = presets.find_preset(key)
        [code] = re.findall(r"```python\n(.*?)```", preset.explainer, re.DOTALL)
        from simulation.scene import Scene

        built_by_hand = Scene()
        namespace = {"scene": built_by_hand, **{name: getattr(quantity, name) for name in quantity.__all__}}
        exec(code, namespace)
        built_by_preset = presets.load(preset)
        assert readings.snapshot(built_by_hand) == readings.snapshot(built_by_preset), key


def test_the_two_presets_are_linked_from_the_tier_note_and_their_dataset_is_the_record():
    note = (ROOT / "docs/notes/tier_notes/tier14d.md").read_text(encoding="utf-8")
    assert "(preset:BLACK_BODY_FIRAS)" in note
    assert "(preset:SIRIUS_B_DEGENERATE)" in note
    assert find("SIRIUS B").measurements["radius"].value.value == 0.008098


BOSE_KEYS = ("BOSE_CONDENSATE_RB87_BOX", "BOSE_TRAP_FINITE_SIZE")


def test_the_bose_presets_are_registered_and_hold_one_body_at_rest():
    for key in BOSE_KEYS:
        preset = presets.find_preset(key)
        assert preset in tier14d.TIER14D_PRESETS
        assert preset.tier == "14d"
        scene = presets.load(preset)
        [body] = scene.objects()
        assert scene.reading(body.id).v.value == 0.0


def test_the_bose_explainers_have_the_seven_sections_in_order():
    for key in BOSE_KEYS:
        text = presets.find_preset(key).explainer
        positions = [text.index(section) for section in SECTIONS]
        assert positions == sorted(positions)


def test_the_box_explainer_quotes_the_engine_s_mass_critical_temperature_range_and_fractions():
    from physics.electromagnetism.charge.units import ATOMIC_MASS_UNIT
    from physics.quantum.statistics.condensation import condensate_fraction_box

    text = presets.find_preset("BOSE_CONDENSATE_RB87_BOX").explainer
    mass_u = tier14d.rb87_atomic_mass().value / ATOMIC_MASS_UNIT.value
    assert f"{mass_u:.9f} u" in text  # 86.909180529 u, the AME 2020 row
    tc = tier14d.box_critical_temperature()
    assert f"{tc.value * 1e9:.2f} nK" in text  # 398.33 nK
    assert f"{tc.lower * 1e9:.6f} to {tc.upper * 1e9:.6f} nK" in text
    for x in (0.25, 0.5, 0.75, 0.9):
        assert f"{condensate_fraction_box(x * tc.value, tc).value:.10f}" in text


def test_the_trap_explainer_quotes_the_leading_order_the_model_error_and_the_exact_level_sum():
    text = presets.find_preset("BOSE_TRAP_FINITE_SIZE").explainer
    t0 = tier14d.trap_critical_temperature()
    error = tier14d.trap_finite_size_error()
    discrete = tier14d.trap_discrete_critical_temperature()
    assert f"{t0.value * 1e9:.4f} nK" in text  # 209.5066 nK
    assert f"{error.value * 1e9:.4f} nK" in text  # 3.2837 nK
    assert f"{discrete * 1e9:.4f} nK" in text  # 206.1672 nK
    assert "0.727504" in text  # zeta(2) / (2 zeta(3)^(2/3))
    assert abs(discrete - (t0.value - error.value)) < error.value  # the next order lies inside the carried error
