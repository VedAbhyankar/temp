"""Tier 14e.3's presets: the Sun's proton–proton chain, three calculators in which no body moves.

PP_CHAIN_GAMOW_PEAK sets a proton at rest for the reaction at the standard solar model's centre: its Gamow peak,
its reactivity and its energy rate, from the engine's solar module. SOLAR_CORE_LUMINOSITY is the luminosity of an
n = 3 polytrope of the Sun's mass and radius at two mean molecular weights, the zero-age μ = 0.6135 and the centre's
μ_c = 0.8549, beside the Sun's luminosity. PP_NEUTRINO_FLUX is the pp neutrino flux that the luminosity requires, with
the measured fluxes of the SNO and Homestake records beside it (they measure other fluxes: no verdict). The readings
are computed by engine/tier14e_nuclei/solar.py; each range is first order, as the module states.
"""

import math

from engine.tier0_kinematics_scalar.quantity import METRE, METRE_PER_SECOND, SECOND, decimal
from engine.tier1_vectors.vector import Vector2
from engine.tier2_dynamics.units import KILOGRAM
from engine.tier14e_nuclei import solar
from engine.tier0_kinematics_scalar.quantity import Quantity
from simulation.data import Measurement, ModelError
from simulation.datasets.solar_neutrinos import FLUX, SOLAR_NEUTRINOS
from simulation.presets.preset import Preset

ONE_SECOND = decimal("1", SECOND)
PROTON_KG = 1.67262192369e-27  # kg (CODATA 2018)
SOLAR_MASS_KG = solar.SOLAR_GM / solar.G_SI  # kg: the Sun's GM over G (Tier 19's units)
STANDARD_CENTRE_K = 15.696e6  # K: Bahcall, Pinsonneault and Basu (2001), Table 5, row "Standard"
STANDARD_CENTRE_DENSITY = 1.527e5  # kg m⁻³: the same row, 152.7 g cm⁻³
STANDARD_CENTRE_HYDROGEN = 0.3397  # X_c, the same row (0.340 in the text)
ZERO_AGE_MU = solar.SOLAR_MU  # 0.6135
# The standard solar model's neutrino fluxes other than pp, cm⁻² s⁻¹: N. Vinyoles et al., 'A new generation of standard
# solar models', ApJ 835, 202 (2017), Table 6, column B16-GS98, read on 2026-10-19 (ar5iv.labs.arxiv.org/html/1611.09867).
# Each pep, 7Be, 8B, hep or CNO neutrino stands in a cycle for one pp neutrino, so their sum is the share of the
# luminosity constraint's flux that is not pp: the model error of the constraint read as the pp flux (item 72).
SSM_OTHER_FLUXES = {
    "pep": 1.44e8, "7Be": 4.93e9, "8B": 5.46e6, "hep": 7.98e3, "13N": 2.78e8, "15O": 2.05e8, "17F": 5.29e6,
}
SSM_OTHER_SOURCE = "Vinyoles et al. (2017), ApJ 835, 202, Table 6, B16-GS98: the pep, 7Be, 8B, hep and CNO fluxes, summed"
CENTRE_MU = 0.8549  # μ_c, the standard model's centre (the same row's composition)


def _calculator(name, mass_kg):
    """A plane, one second, and the body `name` at rest at the origin with mass `mass_kg`: nothing moves."""

    def build(scene):
        scene.set_axes(2)
        scene.set_step_size(ONE_SECOND)
        origin = Vector2(decimal("0", METRE), decimal("0", METRE))
        still = Vector2(decimal("0", METRE_PER_SECOND), decimal("0", METRE_PER_SECOND))
        scene.add_body(name, origin, still, mass=decimal(f"{mass_kg:.10e}", KILOGRAM))
        scene.stop_at_time(ONE_SECOND)

    return build


def centre_rates():
    """The Gamow peak, E_0 and Δ in keV, the reactivity in cm³ s⁻¹ with its quadrature error, and the energy rate in
    erg g⁻¹ s⁻¹ at the standard model's centre, each with its range from the S-factor's printed uncertainties (first
    order, one at a time) and the first omitted term of the S-factor (A14e.6)."""
    kt = solar.kt_kev(STANDARD_CENTRE_K)
    e_g = solar.gamow_energy_kev(1, 1)
    peak = solar.gamow_peak_kev(e_g, kt)
    width = solar.gamow_width_kev(e_g, kt)
    reactivity = solar.reactivity_cm3_per_s(STANDARD_CENTRE_K, with_error=True)
    rel_s0 = solar.S0_SIGMA_KEV_B / solar.S0_KEV_B
    rel_slope = (
        solar.reactivity_cm3_per_s(STANDARD_CENTRE_K, slope=solar.SLOPE_PER_MEV + solar.SLOPE_SIGMA_PER_MEV)
        / reactivity.value
        - 1.0
    )
    model = solar.quadratic_model_error(STANDARD_CENTRE_K)
    energy = solar.energy_rate_w_per_kg(STANDARD_CENTRE_K, STANDARD_CENTRE_DENSITY, STANDARD_CENTRE_HYDROGEN)
    return {
        "E_G": e_g,
        "E0": peak,
        "width": width,
        "reactivity": reactivity.value,
        "quadrature": reactivity.error / reactivity.value,
        "rel_s0": rel_s0,
        "rel_slope": abs(rel_slope),
        "model": model,
        "erg_per_g_s": energy * 1.0e4,
    }


def luminosity_readings():
    """The polytrope's nuclear power at μ = 0.6135 and at μ_c = 0.8549, in W, with the photon power's lower end and the
    reactivity's S_0 uncertainty and model error (A14e.6, A14e.7)."""
    zero_age = solar.polytrope_luminosity_w(ZERO_AGE_MU)
    centre = solar.polytrope_luminosity_w(CENTRE_MU)
    return zero_age, centre


def luminosity_sweep():
    """(μ, nuclear power / L_sun) for the mean molecular weights from 0.6135 to 0.8549 in five steps."""
    rows = []
    for index in range(5):
        mu = ZERO_AGE_MU + (CENTRE_MU - ZERO_AGE_MU) * index / 4.0
        rows.append((mu, solar.polytrope_luminosity_w(mu).value / solar.SOLAR_LUMINOSITY_W))
    return rows


def flux_range():
    """The pp neutrino flux the Sun's photon power requires, cm⁻² s⁻¹, as (low, high) (A14e.7)."""
    return solar.pp_neutrino_flux_range(solar.SOLAR_LUMINOSITY_W)


def flux_evidence(scene):
    """The luminosity constraint's pp flux beside Borexino's measured pp flux (2015 slide summary; A14e.7).

    The prediction is the midpoint of the luminosity range; its standard uncertainty is the rectangular distribution's,
    half the range over √3 (JCGM 100:2008, 4.3.7). The measurement's uncertainty is the record's total, as the slides
    give it. Both enter in quadrature (JCGM 100:2008, 5.1.2; A0.40)."""
    low, high = flux_range()
    midpoint = 0.5 * (low + high) * 1.0e4  # cm⁻² s⁻¹ → m⁻² s⁻¹
    theory_sigma = 0.5 * (high - low) * 1.0e4 / math.sqrt(3.0)  # A14e.8: rectangular, half-width over √3
    measured =SOLAR_NEUTRINOS.measurements["Borexino pp flux, cm^-2 s^-1"]
    both = math.sqrt(measured.sigma.value**2 + theory_sigma**2)
    combined = Measurement(
        measured.label,
        measured.value,
        decimal(f"{both:.6e}", FLUX),
        measured.source,
        f"{measured.note}; its sigma in quadrature with the luminosity constraint's range, "
        f"{theory_sigma:.3e} m^-2 s^-1 (rectangular, half-width over sqrt 3)",
    )
    prediction = decimal(f"{midpoint:.9e}", FLUX)
    theory = "Luminosity constraint, the midpoint of the range from A14e.7 (neutrinos between 0 and the endpoint)"
    other = sum(SSM_OTHER_FLUXES.values()) * 1.0e4  # cm⁻² s⁻¹ → m⁻² s⁻¹: the non-pp share of the constraint
    model = ModelError(Quantity(other, FLUX), "sourced estimate", SSM_OTHER_SOURCE)
    return [(theory, prediction, combined, model)]


TIER14E_SOLAR_PRESETS = [
    Preset(
        "PP_CHAIN_GAMOW_PEAK",
        "The pp reaction at the Sun's centre: the Gamow peak at 6.09 keV and the energy rate",
        "A proton pair at the standard solar model's centre, 15.696 million kelvin: the Gamow peak lies at 6.09 keV, "
        "the reactivity is 1.59 × 10⁻⁴³ cm³ s⁻¹, and the centre releases 10.8 erg per gram per second. The Sun's mean "
        "is 1.93. The Gamow factor is Tier 14e.1's; the cross section is Adelberger et al.'s.",
        _calculator("p", PROTON_KG),
        focus="p",
        view="plane",
        tier="14e",
    ),
    Preset(
        "SOLAR_CORE_LUMINOSITY",
        "The Sun's luminosity from an n = 3 core: 0.45 of it at the zero-age composition",
        "An n = 3 polytrope of the Sun's mass and radius, its centre at μ = 0.6135: the pp chain's energy, integrated over "
        "its mass, gives 0.45 of the Sun's 3.828 × 10²⁶ W. At the centre's own μ_c = 0.8549 the same ball gives 1.85 of it. "
        "The luminosity is steep in the centre's temperature, and the two ends of μ bracket the Sun.",
        _calculator("Sun", SOLAR_MASS_KG),
        focus="Sun",
        view="plane",
        tier="14e",
    ),
    Preset(
        "PP_NEUTRINO_FLUX",
        "The pp neutrino flux the Sun's photons require: 6.4 × 10¹⁰ per square centimetre per second",
        "Two pp neutrinos per cycle of four protons, and 26.73 MeV of photons per cycle: the Sun's photon power requires "
        "a pp neutrino flux at the Earth of 6.36 to 6.56 × 10¹⁰ cm⁻² s⁻¹. Borexino's measured pp flux, (6.6 ± 0.7) × 10¹⁰, "
        "stands beside it: with the other branches' 8.6 per cent share carried as the model error, they agree at 0.16 standard uncertainties.",
        _calculator("pp", PROTON_KG),
        focus="pp",
        view="plane",
        tier="14e",
        evidence=flux_evidence,
    ),
]
