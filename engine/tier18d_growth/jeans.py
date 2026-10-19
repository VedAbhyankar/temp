"""Tier 18d - the Jeans length and the baryons' sound speed before and after recombination (A18.9).

The Jeans length of a fluid of sound speed c_s and density rho is lambda_J = c_s sqrt(pi / (G rho)): a mode longer than
lambda_J grows, and a shorter one is held up by pressure. Before recombination the baryons are coupled to the photons,
and their sound speed is the photon-baryon fluid's,

    c_s^2 = c^2 / (3 (1 + R)),   R = 3 rho_b / (4 rho_gamma),

with rho_gamma = a T^4 / c^2 and T = T0 (1 + z). After recombination the baryons are a neutral-to-ionised gas that cools
adiabatically, T_b = T0 (1 + z)^2 / (1 + z_dec), and its sound speed is c_s^2 = (5/3) k T_b / (mu m_p), with the mean
molecular weight mu(x_e) = 1 / (X (1 + x_e) + Y / 4) from 18c's free-electron fraction x_e (Saha, A18.4).

The fluid is a continuum only where lambda_J exceeds the mean particle spacing n^(-1/3) (A18.9, checked by
check_continuum). Constants are exact in SI 2019 (c, k, h); G and m_p are CODATA 2022 (Tier 0's records).
"""

import math

from engine.tier0_kinematics_scalar.records import CODATA_2022
from engine.tier18a_cosmology.units import MEGAPARSEC_M
from engine.tier18c_recombination.optical_depth import redshift_tau_one
from engine.tier18c_recombination.recombination import OMEGA_B_H2, T0_FIRAS, Y_P, free_electron_fraction

C_SI = 299792458.0  # m/s, exact (SI 2019)
K_B = 1.380649e-23  # J/K, exact (SI 2019)
PLANCK_H = 6.62607015e-34  # J s, exact (SI 2019)
G_SI = CODATA_2022["gravitational constant"].value.value  # m^3 kg^-1 s^-2, CODATA 2022
PROTON_MASS = CODATA_2022["proton mass"].value.value  # kg, CODATA 2022
SIGMA_SB = 2.0 * math.pi**5 * K_B**4 / (15.0 * PLANCK_H**3 * C_SI**2)  # W m^-2 K^-4, exact from the exact constants
RADIATION_CONSTANT = 4.0 * SIGMA_SB / C_SI  # J m^-3 K^-4
HUBBLE_100_PER_S = 1.0e5 / MEGAPARSEC_M  # 100 km/s/Mpc in s^-1 (the h = 1 unit of the critical density)
CRITICAL_PER_H2 = 3.0 * HUBBLE_100_PER_S**2 / (8.0 * math.pi * G_SI)  # kg/m^3 per h^2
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
    """c_s = c / sqrt(3 (1 + R)) in m/s, the photon-baryon fluid before recombination (A18.9)."""
    return C_SI / math.sqrt(3.0 * (1.0 + baryon_load(z, omega_b_h2, t0)))


_DECOUPLING = {}  # memo of z_dec by its inputs: the bracket search is the costly step


def last_scattering_redshift(omega_b_h2=OMEGA_B_H2[0], t0=T0_FIRAS[0]):
    """z_dec: the middle of 18c's bracket where tau = 1, the redshift the baryons decouple from the photons (A18.6)."""
    key = (omega_b_h2, t0)
    if key not in _DECOUPLING:
        lo, hi = redshift_tau_one(omega_b_h2, t0)
        _DECOUPLING[key] = 0.5 * (lo + hi)
    return _DECOUPLING[key]


def baryon_temperature(z, omega_b_h2=OMEGA_B_H2[0], t0=T0_FIRAS[0]):
    """T_b(z) = T0 (1 + z)^2 / (1 + z_dec) in kelvin, after decoupling: the adiabatic gas that matches T_gamma at z_dec."""
    z_dec = last_scattering_redshift(omega_b_h2, t0)
    if z > z_dec:  # A18.9: the adiabatic law holds only after decoupling
        raise ValueError(f"A18.9: z = {z} is above the decoupling redshift {z_dec:.1f}; the baryons are coupled there")
    return t0 * (1.0 + z) ** 2 / (1.0 + z_dec)


def mean_molecular_weight(z, omega_b_h2=OMEGA_B_H2[0], t0=T0_FIRAS[0]):
    """mu(x_e) = 1 / (X (1 + x_e) + Y / 4): the mass per particle in units of m_p, from 18c's x_e (Saha, A18.4)."""
    x_e = free_electron_fraction(z, omega_b_h2, t0, X_HYDROGEN)
    return 1.0 / (X_HYDROGEN * (1.0 + x_e) + Y_HELIUM / 4.0)


def sound_speed_after_recombination(z, omega_b_h2=OMEGA_B_H2[0], t0=T0_FIRAS[0]):
    """c_s = sqrt((5/3) k T_b / (mu m_p)) in m/s, the baryons after decoupling (A18.9)."""
    t_b = baryon_temperature(z, omega_b_h2, t0)
    mu = mean_molecular_weight(z, omega_b_h2, t0)
    return math.sqrt(5.0 / 3.0 * K_B * t_b / (mu * PROTON_MASS))


def jeans_length(c_s, rho):
    """lambda_J = c_s sqrt(pi / (G rho)) in metres, the length a fluid of sound speed c_s and density rho holds up (A18.9)."""
    if rho <= 0.0 or c_s <= 0.0:
        raise ValueError("A18.9: the Jeans length needs a positive sound speed and density")
    return c_s * math.sqrt(math.pi / (G_SI * rho))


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
