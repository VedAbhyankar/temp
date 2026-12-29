"""The photon gas: black-body radiation as the Bose-Einstein occupation of the modes of a cavity (A14d.1).

A mode of frequency nu holds on average n = 1/(e^x - 1) photons, with x = h nu / (k T) (Bose 1924, Z.
Phys. 26, 178). A photon carries h nu, and a cavity holds 8 pi nu^2 / c^3 modes per unit volume and per unit
frequency, two polarisations included. So the energy density per unit frequency is

    u(nu, T) = 8 pi h nu^3 / c^3 / (e^x - 1),

which tends, as x -> 0, to 8 pi nu^2 k T / c^3: Tier 12's equipartition value (A12.1), a mode holding k T. The
peak of u in nu lies where x satisfies 3 (1 - e^-x) = x, and the total energy density is a T^4 with
a = 8 pi^5 k^4 / (15 h^3 c^3).

Spectra are computed in binary64 from the decimals of the constants, each rounded to binary64 (a relative error
near 1e-16). The peak root and the energy density carry ranges, as Quantities.
"""

TIER = (14, "d")  # the tier that introduced this module

import math

from physics.electromagnetism.charge.units import SPEED_OF_LIGHT
from physics.thermodynamics.units import BOLTZMANN
from physics.quantum.statistics.units import PI, PLANCK
from mathematics.core.quantity import DIMENSIONLESS, Quantity

_H = PLANCK.value
_K = BOLTZMANN.value
_C = SPEED_OF_LIGHT.value
_NEWTON_SLOPE_BOUND = 0.81  # min |3 e^-x - 1| on [2.8, 2.9] is 0.8176 (at 2.8): the root's slope, bounded below


def _peak_residual(x):
    """3 (1 - e^-x) - x, zero at the peak of u in x."""
    return 3.0 * (1.0 - math.exp(-x)) - x


def _peak_slope(x):
    return 3.0 * math.exp(-x) - 1.0


def peak_root():
    """The root x of 3 (1 - e^-x) = x, the peak of x^3 / (e^x - 1), found by Newton's method from x = 3.

    The range: the Newton iterate's residual r gives |x - x*| at most (|r| + 1e-14) / 0.82, the 1e-14 covering
    the rounding of the residual's own terms (each near 3, so a few binary64 units).
    """
    x = 3.0
    for _ in range(50):
        step = _peak_residual(x) / _peak_slope(x)
        x -= step
        if abs(step) < 1e-15:
            break
    radius = (abs(_peak_residual(x)) + 1e-14) / _NEWTON_SLOPE_BOUND
    return Quantity(x, DIMENSIONLESS, radius=radius)


def peak_frequency(temperature):
    """The frequency where u peaks, nu = x k T / h, a Quantity in Hz; its range is the root's and the
    temperature's, as Quantity arithmetic carries them."""
    return peak_root() * BOLTZMANN * temperature / PLANCK


def radiation_constant():
    """a = 8 pi^5 k^4 / (15 h^3 c^3), in J m^-3 K^-4, from the exact constants by Quantity arithmetic."""
    return 8 * PI**5 * BOLTZMANN**4 / (15 * PLANCK**3 * SPEED_OF_LIGHT**3)


def photon_energy_density(temperature):
    """The total energy density a T^4 of the photon gas, in J/m^3, a Quantity with its range."""
    return radiation_constant() * temperature**4


def bose_einstein_occupation(nu, t, chemical_potential=0.0):
    """The mean number of photons in a mode of frequency nu (Hz) at temperature t (K): 1/(e^x - 1)."""
    if chemical_potential != 0.0:  # A14d.1: a photon gas is in equilibrium with no chemical potential
        raise ValueError(f"A14d.1: a photon gas has no chemical potential; got {chemical_potential}")
    if nu <= 0.0 or t <= 0.0:
        raise ValueError(f"a mode's frequency and the temperature are positive; got {nu}, {t}")
    return 1.0 / math.expm1(_H * nu / (_K * t))


def planck_density(nu, t):
    """u(nu, T) = 8 pi h nu^3 / c^3 times the occupation, in J/m^3 per Hz."""
    if nu == 0.0:
        return 0.0  # the limit of u as nu -> 0: u ~ nu^2 k T
    return 8.0 * math.pi * _H * nu**3 / _C**3 * bose_einstein_occupation(nu, t)


def rayleigh_jeans_density(nu, t):
    """8 pi nu^2 k T / c^3 in J/m^3 per Hz: equipartition, a mode holding k T, with no peak."""
    return 8.0 * math.pi * nu**2 * _K * t / _C**3


def rayleigh_jeans_energy_below(nu_cut, t):
    """The integral of the Rayleigh-Jeans density from 0 to nu_cut: 8 pi k T nu_cut^3 / (3 c^3), in J/m^3.
    It has no finite limit as nu_cut grows."""
    return 8.0 * math.pi * _K * t * nu_cut**3 / (3.0 * _C**3)


def planck_energy_density_by_quadrature(t, intervals=4000):
    """The integral of u over nu, from 0 to 60 k T / h (the part beyond x = 60 is below 2e-21 of the total),
    by Simpson's rule with `intervals` panels, and with half as many.

    Returns (S, error): S is the Simpson sum with `intervals` panels, in J/m^3; error = |S - S_half| / 15 is
    Richardson's estimate of S's error, Simpson's error falling as the fourth power of the panel width.
    """
    top = 60.0 * _K * t / _H

    def simpson(n):
        step = top / n
        total = planck_density(0.0, t) + planck_density(top, t)
        for i in range(1, n):
            weight = 4.0 if i % 2 else 2.0
            total += weight * planck_density(i * step, t)
        return total * step / 3.0

    fine = simpson(intervals)
    coarse = simpson(intervals // 2)
    return fine, abs(fine - coarse) / 15.0
