"""Tier 18d - the Jeans length and mass of the baryons before and after decoupling (A18.9).

The Jeans length of a fluid of sound speed c_s and density rho is lambda_J = c_s sqrt(pi / (G rho)), and its Jeans mass
is M_J = (pi / 6) rho lambda_J^3 (Jeans 1902): a mode longer than lambda_J grows, and a shorter one is held up by
pressure. Before decoupling the baryons ride the photons, and their sound speed is the photon-baryon fluid's,

    c_s^2 = c^2 / (3 (1 + R)),   R = 3 rho_b / (4 rho_gamma),

with rho_gamma = a T^4 / c^2 and T = T0 (1 + z). After decoupling the gas is adiabatic, T_b = T0 (1 + z)^2 / (1 + z_*),
and c_s^2 = (5/3) k T_b / (mu m_p), with mu(x_e) = 1 / (X (1 + x_e) + Y / 4) from 18c's free-electron fraction x_e.

The decoupling redshift is Planck 2018's measured z_* (Table 2). Saha's tau = 1 redshift is set aside: 18c shows that Saha's model
breaks down against z_*, so the z_* value is the one used here, and Saha's value enters only as the comparison that
shows the breakdown (saha_tau_one_sound_speed). The fluid is a continuum only where lambda_J exceeds the mean particle
spacing n^(-1/3) (A18.9, check_continuum). Constants are exact in SI 2019 (c, k, h); G and m_p are CODATA 2022 (Tier 0).
"""

TIER = (18, "d")  # the tier that introduced this module

import math

from physics.kinematics.records import CODATA_2022
from physics.cosmology.expansion.units import MEGAPARSEC_M
from physics.cosmology.recombination.optical_depth import redshift_tau_one
from physics.cosmology.recombination.recombination import (
    OMEGA_B_H2,
    T0_FIRAS,
    Y_P,
    free_electron_fraction,
)

C_SI = 299792458.0  # m/s, exact (SI 2019)
K_B = 1.380649e-23  # J/K, exact (SI 2019)
PLANCK_H = 6.62607015e-34  # J s, exact (SI 2019)
G_SI = CODATA_2022["gravitational constant"].value.value  # m^3 kg^-1 s^-2, CODATA 2022
PROTON_MASS = CODATA_2022["proton mass"].value.value  # kg, CODATA 2022
SIGMA_SB = 2.0 * math.pi**5 * K_B**4 / (15.0 * PLANCK_H**3 * C_SI**2)  # W m^-2 K^-4, exact from the exact constants
RADIATION_CONSTANT = 4.0 * SIGMA_SB / C_SI  # J m^-3 K^-4
HUBBLE_100_PER_S = 1.0e5 / MEGAPARSEC_M  # 100 km/s/Mpc in s^-1 (the h = 1 unit of the critical density)
CRITICAL_PER_H2 = 3.0 * HUBBLE_100_PER_S**2 / (8.0 * math.pi * G_SI)  # kg/m^3 per h^2
Z_STAR = (1089.92, 0.25)  # Planck 2018 Table 2, z_* (1807.06209; record PLANCK_Z_STAR in simulation/datasets/cosmology.py)
BOX_SIGMAS = 3.0  # the box each range spans: 3 standard uncertainties either side (A0.40, docs/guides/data.md)
Y_HELIUM = Y_P[0]
X_HYDROGEN = 1.0 - Y_HELIUM


def baryon_density(z, omega_b_h2=OMEGA_B_H2[0]):
    """rho_b(z) in kg/m^3: the baryons' share of the critical density, diluted as (1 + z)^3."""
    return omega_b_h2 * CRITICAL_PER_H2 * (1.0 + z) ** 3


def photon_density(z, t0=T0_FIRAS[0]):
    """rho_gamma(z) in kg/m^3: the black-body energy a T^4 over c^2, at T = T0 (1 + z)."""
    return RADIATION_CONSTANT * (t0 * (1.0 + z)) ** 4 / C_SI**2


def baryon_load(z, omega_b_h2=OMEGA_B_H2[0], t0=T0_FIRAS[0]):
    """R = 3 rho_b / (4 rho_gamma), the baryon loading of the photon-baryon fluid (A18.9)."""
    return 0.75 * baryon_density(z, omega_b_h2) / photon_density(z, t0)


def sound_speed_before_recombination(z, omega_b_h2=OMEGA_B_H2[0], t0=T0_FIRAS[0]):
    """c_s = c / sqrt(3 (1 + R)) in m/s, the photon-baryon fluid before decoupling (A18.9)."""
    return C_SI / math.sqrt(3.0 * (1.0 + baryon_load(z, omega_b_h2, t0)))


def baryon_temperature(z, z_dec=Z_STAR[0], t0=T0_FIRAS[0]):
    """T_b(z) = T0 (1 + z)^2 / (1 + z_dec) in kelvin, after decoupling at z_dec: the adiabatic gas that matches T_gamma
    there (A18.9). z_dec defaults to Planck's z_*."""
    if z > z_dec:  # A18.9: the adiabatic law holds only after decoupling
        raise ValueError(f"A18.9: z = {z} is above the decoupling redshift {z_dec:.2f}; the baryons are coupled there")
    return t0 * (1.0 + z) ** 2 / (1.0 + z_dec)


def mean_molecular_weight(z, omega_b_h2=OMEGA_B_H2[0], t0=T0_FIRAS[0]):
    """mu(x_e) = 1 / (X (1 + x_e) + Y / 4): the mass per particle in units of m_p, with 18c's x_e (Saha, A18.4)."""
    x_e = free_electron_fraction(z, omega_b_h2, t0, X_HYDROGEN)
    return 1.0 / (X_HYDROGEN * (1.0 + x_e) + Y_HELIUM / 4.0)


def neutral_molecular_weight():
    """mu at x_e = 0: the neutral gas, the limit the post-decoupling gas approaches (its model error's comparison)."""
    return 1.0 / (X_HYDROGEN + Y_HELIUM / 4.0)


def molecular_weight_bounds(z, omega_b_h2=OMEGA_B_H2[0], t0=T0_FIRAS[0]):
    """(mu at x_e = 1, mu at Saha's x_e): the interval that holds the gas's true mu at z after decoupling (A18.9).

    Saha's x_e is a lower bound on the true x_e there: 18c finds Saha's tau = 1 at z = 1291, above Planck's z_*, so Saha
    recombines the gas too early and leaves too few free electrons at z_*. The true x_e therefore lies in [x_e(Saha), 1]
    (hydrogen ionised at most once, helium neutral as in mean_molecular_weight), and mu, which falls as x_e rises, lies
    between the two ends. The true x_e at z_* is to read; until it is, this interval is the model error of mu."""
    ionised = 1.0 / (X_HYDROGEN * 2.0 + Y_HELIUM / 4.0)
    return ionised, mean_molecular_weight(z, omega_b_h2, t0)


def sound_speed_after_bounds(z, omega_b_h2=OMEGA_B_H2[0], t0=T0_FIRAS[0], z_dec=Z_STAR[0]):
    """(low, high) of the after-decoupling sound speed in m/s over molecular_weight_bounds (A18.9): low is Saha's mu,
    high the hydrogen fully ionised. c_s goes as mu^(-1/2), so the ends are exact for the stated interval of mu."""
    ionised, saha = molecular_weight_bounds(z, omega_b_h2, t0)
    low = sound_speed_after_recombination(z, omega_b_h2, t0, z_dec)
    return low, low * math.sqrt(saha / ionised)


def sound_speed_after_recombination(z, omega_b_h2=OMEGA_B_H2[0], t0=T0_FIRAS[0], z_dec=Z_STAR[0]):
    """c_s = sqrt((5/3) k T_b / (mu m_p)) in m/s, the baryons after decoupling at z_dec (A18.9)."""
    t_b = baryon_temperature(z, z_dec, t0)
    mu = mean_molecular_weight(z, omega_b_h2, t0)
    return math.sqrt(5.0 / 3.0 * K_B * t_b / (mu * PROTON_MASS))


def saha_tau_one_sound_speed(z, omega_b_h2=OMEGA_B_H2[0], t0=T0_FIRAS[0]):
    """The same after-decoupling sound speed with Saha's tau = 1 redshift (18c, 1291) for the decoupling: the breakdown
    comparison; the Jeans scales do not use it (18c shows Saha's model breaks down against z_*)."""
    lo, hi = redshift_tau_one(omega_b_h2, t0)
    return sound_speed_after_recombination(z, omega_b_h2, t0, z_dec=0.5 * (lo + hi))


def jeans_length(c_s, rho):
    """lambda_J = c_s sqrt(pi / (G rho)) in metres, the length a fluid of sound speed c_s and density rho holds up (A18.9)."""
    if rho <= 0.0 or c_s <= 0.0:
        raise ValueError("A18.9: the Jeans length needs a positive sound speed and density")
    return c_s * math.sqrt(math.pi / (G_SI * rho))


def jeans_mass(c_s, rho):
    """M_J = (pi / 6) rho lambda_J^3 in kilograms, the mass inside a Jeans length (A18.9)."""
    return math.pi / 6.0 * rho * jeans_length(c_s, rho) ** 3


def mean_particle_spacing(rho, mass_per_particle):
    """n^(-1/3) in metres, the spacing of particles of mass m at density rho: the scale of the fluid's discreteness."""
    number_density = rho / mass_per_particle
    return number_density ** (-1.0 / 3.0)


def check_continuum(length, number_density):
    """A18.9: the continuum fluid holds only where the Jeans length exceeds the particle spacing n^(-1/3); the discrete
    particles' scale is then below the mode. Returns the ratio lambda_J / n^(-1/3); refuses a ratio of at most one."""
    spacing = number_density ** (-1.0 / 3.0)
    ratio = length / spacing
    if not ratio > 1.0:  # A18.9: the fluid's continuum fails where the spacing is not below the Jeans length
        raise ValueError(f"A18.9: the Jeans length {length:.3e} m does not exceed the particle spacing {spacing:.3e} m")
    return ratio


def jeans_grows(wavelength, length):
    """True where a mode of this wavelength grows under gravity: longer than the Jeans length (A18.9)."""
    return wavelength > length


def decoupling_scales(omega_b_h2=OMEGA_B_H2[0], t0=T0_FIRAS[0], z_dec=Z_STAR[0]):
    """The Jeans scales at the decoupling epoch z_dec, just before and just after it: a dict of floats in SI (lambda_J in
    m, M_J in kg, c_s in m/s, rho_b in kg/m^3). Before uses the photon-baryon sound speed, after the adiabatic one."""
    rho = baryon_density(z_dec, omega_b_h2)
    before = sound_speed_before_recombination(z_dec, omega_b_h2, t0)
    after = sound_speed_after_recombination(z_dec, omega_b_h2, t0, z_dec)
    return {
        "rho_b": rho,
        "c_s_before": before,
        "c_s_after": after,
        "lambda_before": jeans_length(before, rho),
        "lambda_after": jeans_length(after, rho),
        "mass_before": jeans_mass(before, rho),
        "mass_after": jeans_mass(after, rho),
    }


def decoupling_range(quantity_name):
    """(low, centre, high) of one of decoupling_scales' quantities over the 3 sigma box of z_*, Omega_b h^2 and T0
    (the 27 corners and the centre; A18.9). The centre must lie between the extremes (monotone over the box)."""
    values = []
    for s_z in (-1.0, 0.0, 1.0):
        for s_b in (-1.0, 0.0, 1.0):
            for s_t in (-1.0, 0.0, 1.0):
                omega = OMEGA_B_H2[0] + s_b * BOX_SIGMAS * OMEGA_B_H2[1]
                t0 = T0_FIRAS[0] + s_t * BOX_SIGMAS * T0_FIRAS[1]
                z_dec = Z_STAR[0] + s_z * BOX_SIGMAS * Z_STAR[1]
                scales = decoupling_scales(omega, t0, z_dec)
                values.append(scales[quantity_name])
    centre = decoupling_scales()[quantity_name]
    low, high = min(values), max(values)
    if not low <= centre <= high:  # A18.9
        raise ValueError(f"A18.9: {quantity_name} at the centre lies outside its box; the range is refused")
    return low, centre, high
