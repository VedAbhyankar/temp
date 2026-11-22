"""Hydrogen's Balmer lines in a stellar atmosphere (Payne 1925, Stellar Atmospheres, Table XXVIII), in Tier 19.

Saha's equation, its partition function and the neutral fraction are Tier 14d's (physics/quantum/statistics/saha.py,
owner ruling note 125). Here are what is a star's: Boltzmann's excitation of the second level, the share of all hydrogen
atoms in n = 2 (the Boltzmann share times Saha's neutral fraction), its peak with the electron pressure, and Payne's
abundances.
"""

TIER = (19, "")  # the tier that introduced this module

import math

from physics.thermodynamics.units import BOLTZMANN
from physics.quantum.statistics.saha import (
    HYDROGEN_IONISATION_ENERGY,
    hydrogen_partition_function,
    neutral_fraction,
)

SECOND_LEVEL_WEIGHT = 8  # g_2: the spin times the four 2s and 2p orbitals
SECOND_LEVEL_ENERGY = HYDROGEN_IONISATION_ENERGY * (1.0 - 1.0 / 4.0)  # J: E_2 above the ground state
# Payne (1925), Table XXVIII, p. 184: the logarithm of the relative abundance a_r, as printed (the H value is 11, the
# printed numeral; Payne's own scale, normalised to the reciprocal of the fractional concentration at marginal appearance).
PAYNE_1925_LOG_A_R = {"H": 11.0, "He": 8.3, "Si": 4.8}


def _positive(name, value):
    if not value > 0.0:
        raise ValueError(f"{name} must be positive, not {value}")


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
