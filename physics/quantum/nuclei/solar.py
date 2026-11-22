"""Tier 14e.3: the Sun's proton–proton chain: the Gamow peak, the reactivity, the energy rate, the luminosity and the
neutrino flux (Gamow 1928; Adelberger et al. 2011; the luminosity constraint of Bahcall and Ulrich 1988).

The pp reaction p + p → d + e⁺ + ν_e has the Gamow factor exp(−sqrt(E_G/E)) of Tier 14e.1's tunnelling, with
E_G = 2 μ c² (π α Z1 Z2)² and μ = m_p / 2. Its reactivity at temperature T is the Maxwell–Boltzmann average

    <σv> = (8 / (π μ))^(1/2) (k T)^(−3/2) ∫_0^∞ S(E) exp(−E/kT − sqrt(E_G/E)) dE,

with the astrophysical S-factor S(E) = S_0 (1 + (S'/S) E) (A14e.6), S_0 = (4.01 ± 0.04) × 10⁻²² keV b and
S'/S = (11.2 ± 0.1) MeV⁻¹ (Adelberger et al. 2011, Table 1 and Eq. 19). The integral is Simpson's rule on N and 2N
intervals, with Richardson's error: the difference of the two sums over 15 is the stated error of the quadrature.

A proton pair's fusion releases the energy of the chain divided among its two fusions: 4 m_p − m_α + 2 m_e = 26.731
MeV per cycle of four protons, two pp fusions per cycle, so 13.366 MeV per fusion before the neutrinos (A14e.7).
The neutrino of each fusion takes between 0 and the endpoint E_max = 2 m_p − m_d − m_e = 0.4202 MeV, so the energy the
photons carry per fusion lies in [13.366 − 0.420, 13.366] MeV. The luminosity of a polytrope of index 3 (Lane 1870;
Eddington 1926) is the integral of this rate over its mass, with the Sun's mass, radius and mean molecular weight
μ = 0.6135 (Eddington's standard model, Tier 19's figures).
"""

TIER = (14, "e")  # the tier that introduced this module

import math

from physics.quantum.statistics.lane_emden import solve_lane_emden

# CODATA 2018 and IAU 2015 values, plain floats (each is a stated constant; their ranges are not carried here
# except where a result names them).
ALPHA = 7.2973525693e-3  # the fine-structure constant (CODATA 2018)
PROTON_MEV = 938.27208816  # m_p c², MeV (CODATA 2018)
ELECTRON_MEV = 0.51099895  # m_e c², MeV (CODATA 2018)
ALPHA_PARTICLE_MEV = 3727.3794066  # m_α c², MeV (CODATA 2018)
DEUTERON_MEV = 1875.612928  # m_d c², MeV (CODATA 2018)
MEV_J = 1.602176634e-13  # J, exact (SI 2019)
KEV_J = 1.602176634e-16  # J, exact (SI 2019)
BARN_M2 = 1.0e-28  # m², exact
KB_EV_PER_K = 8.617333262e-5  # eV/K (CODATA 2018)
KB_J_PER_K = 1.380649e-23  # J/K, exact (SI 2019)
M_P_KG = 1.67262192369e-27  # kg (CODATA 2018)
M_U_KG = 1.66053906660e-27  # kg (CODATA 2018)
G_SI = 6.67430e-11  # m³ kg⁻¹ s⁻² (CODATA 2018)
C_SI = 299792458.0  # m/s, exact
AU_M = 1.495978707e11  # m, exact (IAU 2012)
SOLAR_GM = 1.3271244e20  # m³ s⁻², exact (IAU 2015 B3)
SOLAR_RADIUS_M = 6.957e8  # m, exact (IAU 2015 B3)
SOLAR_LUMINOSITY_W = 3.828e26  # W, exact (IAU 2015 B3)
SOLAR_MU = 0.6135  # the zero-age composition's mean molecular weight (BPS 2001, Table 5; Tier 19's figure)
ZERO_AGE_HYDROGEN = 0.7077  # X_init (BPS 2001, Table 5)

# Adelberger et al. (2011), Rev. Mod. Phys. 83, 195, Table 1: S_11(0) = (4.01 ± 0.04) × 10⁻²² keV b;
# Eq. 19: S'_11/S_11 = (11.2 ± 0.1) MeV⁻¹ (the logarithmic derivative taken from Bahcall and May).
S0_KEV_B = 4.01e-22  # keV b (A14e.6)
S0_SIGMA_KEV_B = 0.04e-22  # keV b
SLOPE_PER_MEV = 11.2  # MeV⁻¹ (A14e.6)
SLOPE_SIGMA_PER_MEV = 0.1  # MeV⁻¹
S_LINEAR_LIMIT_KEV = 30.0  # keV: the linear S-factor is used below this energy (A14e.6); the peak is near 6 keV

# The pp chain's energies (A14e.7): the net energy from the masses, and the neutrino endpoint from the masses.
NET_MEV = 4.0 * PROTON_MEV - ALPHA_PARTICLE_MEV + 2.0 * ELECTRON_MEV  # 4 H atoms → He-4 + 2e⁺ + 2ν, annihilation in
NEUTRINO_ENDPOINT_MEV = 2.0 * PROTON_MEV - DEUTERON_MEV - ELECTRON_MEV  # the pp neutrino's largest energy

SIMPSON_INTERVALS = 400  # N; the quadrature uses N and 2N intervals
PROFILE_STEP = 1e-3  # the Lane–Emden integration step in ξ (A14e.7)

class Reactivity:
    """The pp reactivity, cm³ s⁻¹, and the error of its Simpson quadrature (Richardson's estimate, A14e.6)."""

    __slots__ = ("value", "error")

    def __init__(self, value, error):
        self.value, self.error = value, error


class Luminosity:
    """The nuclear power of the core, W: `value`; its quadrature error, `error`; and the photon power when each
    fusion's neutrino takes the whole endpoint, `photon_low` (A14e.7)."""

    __slots__ = ("value", "error", "photon_low")

    def __init__(self, value, error, photon_low):
        self.value, self.error, self.photon_low = value, error, photon_low


_LUMINOSITY_CACHE = {}  # the polytrope's power by μ: the integral takes seconds, and the presets ask for the same μ


def _positive(name, value):
    if not value > 0.0:  # A14e.6: a temperature and an energy are positive
        raise ValueError(f"{name} is above zero (A14e.6), not {value!r}")
    return value


def net_energy_mev():
    """The energy of 4 p → He-4 + 2 e⁺ + 2 ν with the positrons annihilated, MeV, from the atomic masses (A14e.7)."""
    return NET_MEV


def kt_kev(temperature):
    """k T in keV at the temperature in K (A14e.6)."""
    return KB_EV_PER_K * _positive("the temperature", temperature) / 1000.0


def gamow_energy_kev(z1, z2, mu_c2_mev=PROTON_MEV / 2.0):
    """The Gamow energy E_G = 2 μ c² (π α Z1 Z2)², keV, for charges Z1, Z2 and reduced mass energy μ c² (MeV)."""
    return 2.0 * mu_c2_mev * (math.pi * ALPHA * z1 * z2) ** 2 * 1000.0


def gamow_peak_kev(e_g_kev, kt):
    """The peak of the Maxwell–Boltzmann times the Gamow factor, E_0 = (k T / 2)^(2/3) E_G^(1/3), keV."""
    return (kt / 2.0) ** (2.0 / 3.0) * e_g_kev ** (1.0 / 3.0)


def gamow_width_kev(e_g_kev, kt):
    """The width of the Gamow peak, Δ = (4 / √3) (E_0 k T)^(1/2), keV (Rolfs and Rodney 1988)."""
    return 4.0 / math.sqrt(3.0) * math.sqrt(gamow_peak_kev(e_g_kev, kt) * kt)


def _s_factor_si(energy_kev, slope, s0, quadratic=0.0):
    """S(E) in J m², at E in keV: S_0 (1 + slope E + quadratic E²), the linear form of A14e.6 with its first omitted term
    as `quadratic` (zero for the form used)."""
    x = energy_kev / 1000.0
    return s0 * (1.0 + slope * x + quadratic * x * x) * KEV_J * BARN_M2


def _integral(temperature, slope, s0, intervals, quadratic=0.0):
    """The Simpson sum of S(E) exp(−E/kT − sqrt(E_G/E)) over [0, 40 k T], J m² (the integrand is the Gamow integral)."""
    kt_j = KB_J_PER_K * temperature
    e_g_kev = gamow_energy_kev(1, 1)
    e_g_j = e_g_kev * KEV_J
    top = 40.0 * kt_j
    h = top / intervals
    total = 0.0
    for i in range(intervals + 1):
        e_j = i * h
        if i == 0:
            f = 0.0  # exp(−sqrt(E_G/E)) vanishes at the origin faster than any power
        else:
            e_kev = e_j / KEV_J
            f = _s_factor_si(e_kev, slope, s0, quadratic) * math.exp(-e_j / kt_j - math.sqrt(e_g_j / e_j))
        weight = 1 if i in (0, intervals) else (4 if i % 2 else 2)
        total += weight * f
    return total * h / 3.0


def reactivity_cm3_per_s(temperature, with_error=False, slope=SLOPE_PER_MEV, s0=S0_KEV_B, quadratic=0.0):
    """The pp reactivity <σv> at the temperature in K, cm³ s⁻¹ (A14e.6). With `with_error`, also Richardson's
    estimate of the quadrature error: (S_2N − S_N) / 15 over the Simpson sums with N and 2N intervals. The linear
    S-factor is used only while the Gamow peak lies below S_LINEAR_LIMIT_KEV: a hotter centre is refused."""
    _positive("the temperature", temperature)
    peak = gamow_peak_kev(gamow_energy_kev(1, 1), kt_kev(temperature))
    if peak > S_LINEAR_LIMIT_KEV:  # A14e.6: the linear S-factor's domain
        raise ValueError(
            f"the Gamow peak at {peak:.1f} keV lies above {S_LINEAR_LIMIT_KEV:.0f} keV, where the linear "
            f"S-factor is not used (A14e.6)"
        )
    kt_j = KB_J_PER_K * temperature
    mu_kg = M_P_KG / 2.0
    prefactor = math.sqrt(8.0 / (math.pi * mu_kg)) * kt_j ** -1.5
    coarse = _integral(temperature, slope, s0, SIMPSON_INTERVALS, quadratic)
    fine = _integral(temperature, slope, s0, 2 * SIMPSON_INTERVALS, quadratic)
    value = prefactor * (fine + (fine - coarse) / 15.0) * 1.0e6  # m³ → cm³
    if with_error:
        return Reactivity(value, abs(prefactor * (fine - coarse) / 15.0) * 1.0e6)
    return value


def quadratic_model_error(temperature):
    """The reactivity's fractional change when the first omitted term of the S-factor, (S'/S)² E², is added (A14e.6):
    the model error that the linear form carries. Its size is an estimate; the second derivative is unmeasured."""
    base = reactivity_cm3_per_s(temperature)
    return reactivity_cm3_per_s(temperature, quadratic=SLOPE_PER_MEV**2) / base - 1.0


def energy_rate_w_per_kg(temperature, density, hydrogen, fusion_energy_mev=NET_MEV / 2.0):
    """The rate of energy release per unit mass, W/kg, at the temperature (K), density (kg/m³) and hydrogen mass
    fraction: ε = ½ n_p² <σv> Q_f / ρ with n_p = X ρ / m_p, Q_f the energy per fusion (A14e.7)."""
    n_p = hydrogen * density / M_P_KG
    sigma_v_m3 = reactivity_cm3_per_s(temperature) * 1.0e-6
    fusions_per_volume = 0.5 * n_p * n_p * sigma_v_m3
    return fusions_per_volume * fusion_energy_mev * MEV_J / density


def _lane_emden_nodes(step):
    """θ(ξ) and its slope on the grid ξ_i = i step, from the centre's series to the surface ξ_1 (n = 3)."""
    n = 3.0
    xi = PROFILE_STEP
    theta = 1.0 - xi * xi / 6.0 + n * xi**4 / 120.0
    phi = -xi / 3.0 + n * xi**3 / 30.0
    xi1 = solve_lane_emden(n)[0]
    h = step

    def f(x_, th, ph):
        return ph, -max(th, 0.0) ** n - 2.0 * ph / x_

    # the centre's series gives the first node, ξ_0; the grid then runs at the requested step. The integral from 0 to
    # ξ_0 is of order ξ_0³ and is left out (below 1e-9 of the total).
    x = xi
    nodes = [(x, theta)]
    while x + h <= xi1 + 1e-12:
        k1 = f(x, theta, phi)
        k2 = f(x + h / 2, theta + h / 2 * k1[0], phi + h / 2 * k1[1])
        k3 = f(x + h / 2, theta + h / 2 * k2[0], phi + h / 2 * k2[1])
        k4 = f(x + h, theta + h * k3[0], phi + h * k3[1])
        theta += h / 6 * (k1[0] + 2 * k2[0] + 2 * k3[0] + k4[0])
        phi += h / 6 * (k1[1] + 2 * k2[1] + 2 * k3[1] + k4[1])
        x += h
        nodes.append((x, theta))
    return nodes, xi1


def pp_neutrino_flux_range(photon_power_w):
    """The pp neutrino flux at 1 AU that the photon power requires, cm⁻² s⁻¹, as (low, high): two neutrinos per cycle
    of four protons, the cycle's photon energy Q_net − 2 E_ν with each neutrino between 0 and E_max (A14e.7). The
    neutrinos of the other branches (7Be, 8B, pep) are not in this range."""
    if not photon_power_w > 0.0:  # A14e.7: a photon power is positive
        raise ValueError(f"a photon power is above zero (A14e.7), not {photon_power_w!r}")
    area = 4.0 * math.pi * AU_M**2
    high_cycle_j = (NET_MEV - 2.0 * NEUTRINO_ENDPOINT_MEV) * MEV_J
    low_cycle_j = NET_MEV * MEV_J
    low = 2.0 * photon_power_w / low_cycle_j / area * 1.0e-4
    high = 2.0 * photon_power_w / high_cycle_j / area * 1.0e-4
    return low, high


def _polytrope_luminosity(mu):
    """The nuclear power of the n = 3 polytrope of the Sun's mass and radius at mean molecular weight `mu`:
    L_nuc = (M / ω_3) ∫_0^{ξ_1} ε(ξ) ξ² θ³ dξ, with the centre T_c = μ m_u G M ξ_1 / (4 k R ω_3) and ρ_c = M ξ_1³ /
    (4 π R³ ω_3) (A14e.7). Returns the total power with its range: the photons carry between Q_f − E_max and Q_f per
    fusion. The integral is Simpson's rule on two grids, the error of the coarser one (Richardson) is the stated error."""
    xi1, omega, _ = solve_lane_emden(3.0)
    mass = SOLAR_GM / G_SI
    t_centre = mu * M_U_KG * G_SI * mass * xi1 / (4.0 * KB_J_PER_K * SOLAR_RADIUS_M * omega)
    rho_centre = mass * xi1**3 / (4.0 * math.pi * SOLAR_RADIUS_M**3 * omega)
    hydrogen = ZERO_AGE_HYDROGEN
    fusion_full = NET_MEV / 2.0
    fusion_low = fusion_full - NEUTRINO_ENDPOINT_MEV

    def total(step, fusion_energy):
        nodes, end = _lane_emden_nodes(step)
        values = []
        for xi, theta in nodes:
            if xi > end:
                break
            if theta <= 0.0:
                values.append(0.0)
                continue
            rate = energy_rate_w_per_kg(t_centre * theta, rho_centre * theta**3, hydrogen, fusion_energy)
            values.append(rate * theta**3 * xi * xi)
        m = len(values) - 1
        if m % 2:
            values = values[:-1]
            m -= 1
        s = values[0] + values[-1] + sum((4 if i % 2 else 2) * values[i] for i in range(1, m))
        return s * step / 3.0 * mass / omega

    coarse = total(2.0 * PROFILE_STEP, fusion_full)
    fine = total(PROFILE_STEP, fusion_full)
    value = fine + (fine - coarse) / 15.0
    error = abs(fine - coarse) / 15.0
    # the photons carry the fusion energy less the neutrino: the lowest photon power takes the endpoint from each fusion
    photon_low = total(PROFILE_STEP, fusion_low)
    return Luminosity(value, error, photon_low)


def polytrope_luminosity_w(mu=SOLAR_MU):
    """The core's luminosity at mean molecular weight `mu` (see `_polytrope_luminosity`), cached by μ."""
    if mu not in _LUMINOSITY_CACHE:
        _LUMINOSITY_CACHE[mu] = _polytrope_luminosity(mu)
    return _LUMINOSITY_CACHE[mu]
