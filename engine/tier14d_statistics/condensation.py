"""Bose-Einstein condensation of an ideal gas of N atoms (Einstein 1924, 1925; Bose 1924; Anderson et al. 1995).

Atoms are conserved, so the mean occupations must add to N: N = sum_k 1 / (exp((E_k - mu) / kT) - 1). In a box of
volume V with the free-particle states, the sum becomes an integral over the states, and with lambda_T the thermal
wavelength (h / sqrt(2 pi m k T)),

    n lambda_T^3 = g_{3/2}(z),   g_{3/2}(z) = sum_{k>=1} z^k / k^(3/2),   z = exp(mu / kT).

g_{3/2} is increasing in z and g_{3/2}(1) = zeta(3/2), so the excited states at mu <= 0 hold at most zeta(3/2) per
cell of lambda^3 (A14d.3). Above that density the atoms have no chemical potential to be counted by, and the rest
are the condensate in the ground state. The critical temperature T_c where n lambda^3 = zeta(3/2) is

    k T_c = (2 pi hbar^2 / m) (n / zeta(3/2))^(2/3),       N_0 / N = 1 - (T / T_c)^(3/2) for T below T_c.

In a harmonic trap of mean angular frequency omega_bar, the density of states is E^2 / (2 (hbar omega_bar)^3), and the
excited atoms at mu = 0 number (kT / hbar omega_bar)^3 zeta(3), so

    k T_c = hbar omega_bar (N / zeta(3))^(1/3),            N_0 / N = 1 - (T / T_c)^3 for T below T_c.

Every value is a Quantity whose range is the zeta enclosure's, propagated monotonically (zeta.py). The constants'
float roundings are not carried, as in fermions.py (audit G6).
"""

import math

from engine.tier0_kinematics_scalar.quantity import DIMENSIONLESS, Quantity
from engine.tier12_thermodynamics.units import BOLTZMANN, KELVIN
from engine.tier14d_statistics.units import HBAR
from engine.tier14d_statistics.zeta import zeta_three, zeta_three_halves

# A14d.3: the phase-space density above zeta(3/2) has no chemical potential at or below zero. The series for
# g_{3/2}(z) is summed to z = Z_MAX; its truncation after G32_TERMS terms is below Z_MAX^(G32_TERMS + 1) / (1 - Z_MAX)
# / G32_TERMS^(3/2), about 1e-17 at these values.
_Z_MAX = 0.99
_G32_TERMS = 4000

# A14d.4: the trap's sums are replaced by integrals (the continuum limit). The first omitted term is of relative size
# of order hbar omega_bar / (k T_c), so the check refuses hbar omega_bar / (k T_c) at or above this tolerance, a
# stated choice (its coefficient is to read from Grossmann and Holthaus 1995, and from Ketterle and van Druten 1996).
A14D_4_HBAR_OMEGA_OVER_KT_LIMIT = 0.1


def _bose_g32(z):
    """g_{3/2}(z) = sum_{k=1}^{G32_TERMS} z^k / k^(3/2) for 0 <= z <= Z_MAX: a finite sum of positive terms."""
    total = 0.0
    power = 1.0
    for k in range(1, _G32_TERMS + 1):
        power *= z
        total += power / k**1.5
    return total


def chemical_potential_for_density(phase_space_density):
    """mu / kT for an ideal Bose gas with n lambda_T^3 = phase_space_density, the root z of g_{3/2}(z) = n lambda^3 by
    bisection on [0, Z_MAX]. A density above zeta(3/2) has no root at or below mu = 0: A14d.3 refuses it on its line."""
    if phase_space_density <= 0.0:
        raise ValueError(f"a phase-space density is positive; got {phase_space_density}")
    if phase_space_density > zeta_three_halves().upper:  # A14d.3: no chemical potential at or below zero holds it
        raise ValueError(
            f"A14d.3: no chemical potential at or below zero holds n lambda^3 = {phase_space_density}; "
            f"the excited states hold at most zeta(3/2) = {zeta_three_halves().value} per cell, and the rest condense"
        )
    if _bose_g32(_Z_MAX) < phase_space_density:
        raise ValueError(
            f"the root lies above z = {_Z_MAX}, which the series of this sprint does not reach; "
            f"n lambda^3 = {phase_space_density} is above g_3/2({_Z_MAX})"
        )
    low, high = 0.0, _Z_MAX
    for _ in range(80):
        middle = 0.5 * (low + high)
        if _bose_g32(middle) < phase_space_density:
            low = middle
        else:
            high = middle
    return math.log(0.5 * (low + high))


def critical_temperature_box(number_density, mass):
    """T_c = (2 pi hbar^2 / (m k)) (n / zeta(3/2))^(2/3), in K, for a number density n (m^-3) of atoms of mass m (kg).
    Its range is the range of zeta(3/2), carried through the monotone power."""
    if number_density <= 0.0 or mass <= 0.0:
        raise ValueError(f"a density and a mass are positive; got {number_density}, {mass}")
    zeta = zeta_three_halves()
    prefactor = 2.0 * math.pi * HBAR * HBAR / (mass * BOLTZMANN.value)
    value = prefactor * (number_density / zeta.value) ** (2.0 / 3.0)
    low = prefactor * (number_density / zeta.upper) ** (2.0 / 3.0)  # a larger zeta gives a lower T_c
    high = prefactor * (number_density / zeta.lower) ** (2.0 / 3.0)
    return Quantity.from_ends(value, low, high, KELVIN)


def critical_temperature_trap(atom_number, omega_bar):
    """kT_c = hbar omega_bar (N / zeta(3))^(1/3), so T_c in K, for N atoms in an isotropic harmonic trap of mean
    angular frequency omega_bar (rad/s). A14d.4 refuses a trap whose level spacing is not small against kT_c."""
    if atom_number <= 0 or omega_bar <= 0.0:
        raise ValueError(f"an atom number and a trap frequency are positive; got {atom_number}, {omega_bar}")
    zeta = zeta_three()
    ratio = (zeta.value / atom_number) ** (1.0 / 3.0)  # hbar omega_bar / (k T_c)
    if ratio >= A14D_4_HBAR_OMEGA_OVER_KT_LIMIT:  # A14d.4: the sums are integrals only while the spacing is small
        raise ValueError(
            f"A14d.4: the continuum limit needs hbar omega / kT_c below {A14D_4_HBAR_OMEGA_OVER_KT_LIMIT}; "
            f"got {ratio} for N = {atom_number}"
        )
    prefactor = HBAR * omega_bar / BOLTZMANN.value
    value = prefactor * (atom_number / zeta.value) ** (1.0 / 3.0)
    low = prefactor * (atom_number / zeta.upper) ** (1.0 / 3.0)
    high = prefactor * (atom_number / zeta.lower) ** (1.0 / 3.0)
    return Quantity.from_ends(value, low, high, KELVIN)


def _nominal(x):
    """The nominal float of a Quantity, or the float itself: the comparisons of a branch read the nominal value."""
    return x.value if isinstance(x, Quantity) else float(x)


def _fraction(temperature, critical_temperature, power):
    """1 - (T / T_c)^power, a float, or a dimensionless Quantity whose range is the monotone image of the two ranges:
    the fraction falls as T rises and rises as T_c rises, so its low end takes the highest T and the lowest T_c."""
    if _nominal(temperature) < 0.0 or _nominal(critical_temperature) <= 0.0:
        raise ValueError("a temperature is at or above zero and a critical temperature positive")
    if _nominal(temperature) >= _nominal(critical_temperature):  # A14d.3: no condensate above T_c
        return 0.0
    t_value = temperature.value if isinstance(temperature, Quantity) else float(temperature)
    c_value = critical_temperature.value if isinstance(critical_temperature, Quantity) else float(critical_temperature)
    value = 1.0 - (t_value / c_value) ** power
    if not (isinstance(temperature, Quantity) or isinstance(critical_temperature, Quantity)):
        return value
    t_low, t_high = (temperature.lower, temperature.upper) if isinstance(temperature, Quantity) else (t_value, t_value)
    c_low, c_high = (
        (critical_temperature.lower, critical_temperature.upper)
        if isinstance(critical_temperature, Quantity)
        else (c_value, c_value)
    )
    low = 1.0 - (t_high / c_low) ** power
    high = 1.0 - (t_low / c_high) ** power
    return Quantity.from_ends(value, low, high, DIMENSIONLESS)


def condensate_fraction_box(temperature, critical_temperature):
    """N_0 / N = 1 - (T / T_c)^(3/2) below T_c, and zero at and above it (A14d.3). Arguments may be floats or Quantities;
    a Quantity's range is carried through to the fraction."""
    return _fraction(temperature, critical_temperature, 1.5)


def condensate_fraction_trap(temperature, critical_temperature):
    """N_0 / N = 1 - (T / T_c)^3 below T_c in a harmonic trap, and zero at and above it (A14d.3)."""
    return _fraction(temperature, critical_temperature, 3.0)
