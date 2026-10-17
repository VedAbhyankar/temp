"""Saha's ionisation of hydrogen in a stellar atmosphere (Saha 1920, Phil. Mag. 40, 472; Saha 1921, Proc. R. Soc. A 99,
135), and Payne's use of it for the abundances (Payne 1925, Stellar Atmospheres, Table XXVIII).

For the reaction H <-> p + e, in equilibrium at temperature T with electron density n_e,

    n_p n_e / n_H = (2 g_p / U_0) (2 pi m_e k T / h^2)^(3/2) exp(-chi / kT) = S(T),          (S)

with g_p = 1 the proton's weight, U_0 the neutral atom's partition function over its levels (the ground state's weight
g_1 = 2, the spin), and chi the ionisation energy. The factor 2 is the electron's spin, from its free-particle phase
space. With the electrons' total density n_e = P_e / (k T) fixed by the electron pressure, the neutral fraction of
hydrogen is

    f = n_H / (n_H + n_p) = 1 / (1 + S(T) / n_e).                                          (N)

Boltzmann's excitation of the second level, among the neutral atoms, is g_2 exp(-E_2 / kT) / U_0 with g_2 = 8 and
E_2 = chi (1 - 1/4) (A19.3's levels), so the share of all hydrogen atoms in n = 2 is the product of (N) and that
Boltzmann share. The partition function is summed over the levels n <= 10 (A19.3); the sum over all n diverges for a
hydrogen atom with no continuum lowering, and the cut stands for the dissolution of the highest levels by the fields of
the ions.

The constants are CODATA 2018, the hydrogen ionisation energy being the Rydberg energy with the reduced mass.
"""

import math

from engine.tier11a_charge.units import ELECTRON_MASS
from engine.tier12_thermodynamics.units import BOLTZMANN
from engine.tier14d_statistics.units import PLANCK

ELECTRON_VOLT = 1.602176634e-19  # J, exact (SI 2019)
RYDBERG_ENERGY_EV = 13.605693122994  # eV: R_inf h c, CODATA 2018
PROTON_MASS = 1.67262192369e-27  # kg, CODATA 2018
HYDROGEN_IONISATION_ENERGY = RYDBERG_ENERGY_EV * ELECTRON_VOLT / (1.0 + ELECTRON_MASS.value / PROTON_MASS)  # J: chi
GROUND_WEIGHT = 2  # g_1 of hydrogen: the electron's spin times the one 1s orbital
SECOND_LEVEL_WEIGHT = 8  # g_2: the spin times the four 2s and 2p orbitals
SECOND_LEVEL_ENERGY = HYDROGEN_IONISATION_ENERGY * (1.0 - 1.0 / 4.0)  # J: E_2 above the ground state
HYDROGEN_LEVEL_CUT = 10  # A19.3: the levels n <= 10 enter U_0
LEVEL_CUT_BOUND = 2e-3  # A19.3: the largest relative change of U_0 that a doubling of the cut may make
# Payne (1925), Table XXVIII, p. 184: the logarithm of the relative abundance a_r, as printed (the H value is 11, the
# printed numeral; Payne's own scale, normalised to the reciprocal of the fractional concentration at marginal appearance).
PAYNE_1925_LOG_A_R = {"H": 11.0, "He": 8.3, "Si": 4.8}
THERMAL_WAVELENGTH_FACTOR = (2.0 * math.pi * ELECTRON_MASS.value * BOLTZMANN.value / PLANCK.value**2) ** 1.5


def _positive(name, value):
    if not value > 0.0:
        raise ValueError(f"{name} must be positive, not {value}")


def _levels_sum(temperature, cut):
    """U over the levels n <= cut, each 2 n^2 exp(-E_n / kT) with E_n = chi (1 - 1/n^2) above the ground state."""
    kt = BOLTZMANN.value * temperature
    return sum(
        2.0 * n * n * math.exp(-HYDROGEN_IONISATION_ENERGY * (1.0 - 1.0 / (n * n)) / kt) for n in range(1, cut + 1)
    )


def level_cut_change(temperature, level_cut=HYDROGEN_LEVEL_CUT):
    """The relative change of U_0 when the cut is doubled, from level_cut to 2 level_cut: the effect of the cut (A19.3)."""
    _positive("T", temperature)
    u_cut = _levels_sum(temperature, level_cut)
    return (_levels_sum(temperature, 2 * level_cut) - u_cut) / u_cut


def hydrogen_partition_function(temperature, level_cut=HYDROGEN_LEVEL_CUT):
    """U_0(T) of hydrogen over the levels n <= level_cut. A19.3: refused where doubling the cut changes it by more
    than LEVEL_CUT_BOUND, the cut then being the model's choice and not a negligible truncation."""
    _positive("T", temperature)
    u_cut = _levels_sum(temperature, level_cut)
    change = level_cut_change(temperature, level_cut)
    if change > LEVEL_CUT_BOUND:  # A19.3: the cut's effect is bounded, checked here
        raise ValueError(
            f"A19.3: at T = {temperature} K the levels above n = {level_cut} change U_0 by {change:.2e}, above "
            f"{LEVEL_CUT_BOUND:.0e}; the cut is not negligible here"
        )
    return u_cut


def saha_factor(temperature):
    """S(T) of (S), in m^-3: the right-hand side of Saha's equation, with U_0 from A19.3's cut."""
    _positive("T", temperature)
    kt = BOLTZMANN.value * temperature
    return (2.0 / hydrogen_partition_function(temperature)) * THERMAL_WAVELENGTH_FACTOR * temperature**1.5 * math.exp(
        -HYDROGEN_IONISATION_ENERGY / kt
    )


def electron_density(temperature, electron_pressure):
    """n_e = P_e / (k T), in m^-3, for an electron pressure in N/m²."""
    _positive("T", temperature)
    _positive("P_e", electron_pressure)
    return electron_pressure / (BOLTZMANN.value * temperature)


def neutral_fraction(temperature, electron_pressure):
    """f of (N): the share of hydrogen nuclei that are neutral at this temperature and electron pressure."""
    return 1.0 / (1.0 + saha_factor(temperature) / electron_density(temperature, electron_pressure))


def boltzmann_n2_share(temperature):
    """Boltzmann's share of the neutral atoms in n = 2: g_2 exp(-E_2 / kT) / U_0. It rises with T."""
    _positive("T", temperature)
    return SECOND_LEVEL_WEIGHT * math.exp(-SECOND_LEVEL_ENERGY / (BOLTZMANN.value * temperature)) / (
        hydrogen_partition_function(temperature)
    )


def balmer_n2_fraction(temperature, electron_pressure):
    """N_2 / N_total: the share of all hydrogen atoms in n = 2, the Boltzmann share times Saha's neutral fraction."""
    return neutral_fraction(temperature, electron_pressure) * boltzmann_n2_share(temperature)


def balmer_peak(electron_pressure, low, high, step):
    """The temperature in [low, high] (K, scanned in steps) at which N_2 / N_total is largest, and that share. A largest
    value at either end of the scan is not a peak, and is refused: the peak then lies outside [low, high]."""
    best_t, best_share = low, -1.0
    t = low
    while t <= high + 1e-9:
        share = balmer_n2_fraction(t, electron_pressure)
        if share > best_share:
            best_t, best_share = t, share
        t += step
    if best_t <= low or best_t + step > high + 1e-9:
        raise ValueError(f"the largest N_2 / N_total in [{low}, {high}] K is at the scan's end, {best_t} K: no peak inside")
    return best_t, best_share
