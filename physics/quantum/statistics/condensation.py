"""Bose-Einstein condensation of an ideal gas of N atoms (Einstein 1924, 1925; Bose 1924; Anderson et al. 1995).

Atoms are conserved, so the mean occupations must add to N: N = sum_k 1 / (exp((E_k - mu) / kT) - 1). In a box of
volume V with the free-particle states, the sum becomes an integral over the states, and with lambda_T the thermal
wavelength (h / sqrt(2 pi m k T)),

    n lambda_T^3 = g_{3/2}(z),   g_{3/2}(z) = sum_{k>=1} z^k / k^(3/2),   z = exp(mu / kT).

g_{3/2} is increasing in z and g_{3/2}(1) = zeta(3/2), so the excited states at mu <= 0 hold at most zeta(3/2) per
cell of lambda^3 (A14d.3). Above that density the atoms have no chemical potential to be counted by, and the rest
are the condensate in the ground state. The critical temperature T_c where n lambda^3 = zeta(3/2) is

    k T_c = (2 pi hbar^2 / m) (n / zeta(3/2))^(2/3),       N_0 / N = 1 - (T / T_c)^(3/2) for T below T_c.

In an isotropic harmonic trap of mean angular frequency omega_bar, the level n lies hbar omega_bar n above the ground
state with degeneracy (n+1)(n+2)/2, and the excited atoms at the critical point number

    N_ex(t) = sum_{n>=1} (n+1)(n+2)/2 / (exp(n / t) - 1),   t = kT / (hbar omega_bar),

whose expansion for large t is zeta(3) t^3 + (3/2) zeta(2) t^2 + O(t ln t) (the first term is the integral over the
density of states E^2 / (2 (hbar omega_bar)^3); the second is the level sum's correction). Hence the leading order

    k T_c = hbar omega_bar (N / zeta(3))^(1/3),            N_0 / N = 1 - (T / T_c)^3 for T below T_c,

and the first correction (the model error of the leading order, item 72), from the second term,

    Delta T_c / T_c = -(zeta(2) / (2 zeta(3)^(2/3))) N^(-1/3)   (Grossmann and Holthaus 1995; Dalfovo et al. 1999).

The expansion's first omitted term is relatively (3 zeta(2) / (2 zeta(3))) (hbar omega_bar / kT), so it breaks down
where that reaches 1 (A14d.4); the bound 2 zeta(3) / (3 zeta(2)) is derived from the two zeta enclosures.

Every value is a Quantity whose range is the zeta enclosures' and the mass's, propagated monotonically (zeta.py). The
constants' float roundings are not carried, as in fermions.py (audit G6). The engine takes the mass as an argument; the
AME 2020 record is read by the tests, since engine/ does not import simulation/.
"""

TIER = (14, "d")  # the tier that introduced this module

import math

from mathematics.core.quantity import DIMENSIONLESS, Quantity
from physics.thermodynamics.units import BOLTZMANN, KELVIN
from physics.quantum.statistics.units import HBAR
from mathematics.special.zeta import zeta_enclosure, zeta_three, zeta_three_halves

# A14d.3: the phase-space density above zeta(3/2) has no chemical potential at or below zero. The series for
# g_{3/2}(z) is summed to z = Z_MAX; its truncation after G32_TERMS terms is below Z_MAX^(G32_TERMS + 1) / (1 - Z_MAX)
# / G32_TERMS^(3/2), about 1e-17 at these values.
_Z_MAX = 0.99
_G32_TERMS = 4000

# The number of terms of zeta(2)'s enclosure: its width is about 1/N = 1e-5 relative.
_ZETA_TWO_TERMS = 100000


def _nominal(x):
    """The nominal float of a Quantity, or the float itself: the comparisons of a branch read the nominal value."""
    return x.value if isinstance(x, Quantity) else float(x)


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
    The mass may be a float or a Quantity; the range of T_c is the range of zeta(3/2) and of the mass, carried through the
    monotone dependence (T_c falls as m rises, and rises as zeta(3/2) falls)."""
    if number_density <= 0.0 or _nominal(mass) <= 0.0:
        raise ValueError(f"a density and a mass are positive; got {number_density}, {_nominal(mass)}")
    mass_value = mass.value if isinstance(mass, Quantity) else float(mass)
    mass_low, mass_high = (mass.lower, mass.upper) if isinstance(mass, Quantity) else (mass_value, mass_value)
    zeta = zeta_three_halves()

    def t_c(m, z):
        return 2.0 * math.pi * HBAR * HBAR / (m * BOLTZMANN.value) * (number_density / z) ** (2.0 / 3.0)

    value = t_c(mass_value, zeta.value)
    low = t_c(mass_high, zeta.upper)  # a larger mass or a larger zeta gives a lower T_c
    high = t_c(mass_low, zeta.lower)
    return Quantity.from_ends(value, low, high, KELVIN)


_CACHE = {}


def _zeta_two():
    """zeta(2)'s enclosure, computed once per session and kept in _CACHE."""
    if "zeta_two" not in _CACHE:
        _CACHE["zeta_two"] = zeta_enclosure(2.0, terms=_ZETA_TWO_TERMS)
    return _CACHE["zeta_two"]


def trap_expansion_coefficient():
    """3 zeta(2) / (2 zeta(3)): the first omitted term of N_ex, relative to the leading one, is this times hbar omega / kT.
    A dimensionless Quantity from the two enclosures."""
    z2, z3 = _zeta_two(), zeta_three()
    value = 3.0 * z2.value / (2.0 * z3.value)
    return Quantity.from_ends(value, 3.0 * z2.lower / (2.0 * z3.upper), 3.0 * z2.upper / (2.0 * z3.lower), DIMENSIONLESS)


def trap_breakdown_bound():
    """A14d.4's bound on hbar omega / kT_c: the expansion's first omitted term reaches the leading term at
    2 zeta(3) / (3 zeta(2)) (0.48718), derived from the enclosures of zeta(2) and zeta(3)."""
    return 1.0 / trap_expansion_coefficient().value


def excited_atoms_trap_discrete(t):
    """N_ex(t) = sum_{n>=1} (n+1)(n+2)/2 / (exp(n/t) - 1), the exact discrete count of excited atoms in the trap at
    t = kT / (hbar omega_bar). The sum is cut at n = ceil(60 t) + 1, where each omitted term is below e^(-60) of the
    term before it, so the tail is far below binary64's rounding of the sum."""
    if t <= 0.0:
        raise ValueError(f"t = kT / hbar omega is positive; got {t}")
    levels = int(math.ceil(60.0 * t)) + 1
    total = 0.0
    for n in range(1, levels + 1):
        total += (n + 1) * (n + 2) / 2.0 / math.expm1(n / t)
    return total


def critical_temperature_trap_discrete(atom_number, omega_bar):
    """T_c in K from the exact discrete count: N = N_ex(kT_c / hbar omega_bar), found by bisection on t between half and
    twice the leading-order value. A float, with the bisection's own residual (below 1e-12 of t)."""
    if atom_number <= 0 or omega_bar <= 0.0:
        raise ValueError(f"an atom number and a trap frequency are positive; got {atom_number}, {omega_bar}")
    t0 = (atom_number / zeta_three().value) ** (1.0 / 3.0)
    low, high = 0.5 * t0, 2.0 * t0
    for _ in range(100):
        middle = 0.5 * (low + high)
        if excited_atoms_trap_discrete(middle) < atom_number:
            low = middle
        else:
            high = middle
    return HBAR * omega_bar * 0.5 * (low + high) / BOLTZMANN.value


def critical_temperature_trap(atom_number, omega_bar):
    """kT_c = hbar omega_bar (N / zeta(3))^(1/3), so T_c in K, for N atoms in an isotropic harmonic trap of mean angular
    frequency omega_bar (rad/s). This is the leading order, whose model error is trap_model_error. A14d.4 refuses a trap
    whose hbar omega / kT_c reaches the bound 2 zeta(3) / (3 zeta(2)) of trap_breakdown_bound."""
    if atom_number <= 0 or omega_bar <= 0.0:
        raise ValueError(f"an atom number and a trap frequency are positive; got {atom_number}, {omega_bar}")
    zeta = zeta_three()
    ratio = (zeta.value / atom_number) ** (1.0 / 3.0)  # hbar omega_bar / (k T_c), leading order
    if ratio >= trap_breakdown_bound():  # A14d.4: the expansion of N_ex breaks down where its first omitted term is not small
        raise ValueError(
            f"A14d.4: the expansion of the trap's level sum needs hbar omega / kT_c below "
            f"{trap_breakdown_bound()}; got {ratio} for N = {atom_number}"
        )
    prefactor = HBAR * omega_bar / BOLTZMANN.value
    value = prefactor * (atom_number / zeta.value) ** (1.0 / 3.0)
    low = prefactor * (atom_number / zeta.upper) ** (1.0 / 3.0)
    high = prefactor * (atom_number / zeta.lower) ** (1.0 / 3.0)
    return Quantity.from_ends(value, low, high, KELVIN)


def trap_finite_size_coefficient():
    """zeta(2) / (2 zeta(3)^(2/3)) = 0.727504, the coefficient of N^(-1/3) in the trap's finite-size shift; a Quantity."""
    z2, z3 = _zeta_two(), zeta_three()
    value = z2.value / (2.0 * z3.value ** (2.0 / 3.0))
    return Quantity.from_ends(
        value, z2.lower / (2.0 * z3.upper ** (2.0 / 3.0)), z2.upper / (2.0 * z3.lower ** (2.0 / 3.0)), DIMENSIONLESS
    )


def trap_model_error(atom_number, omega_bar):
    """The model error of the leading-order trap T_c, in K: the magnitude of its first correction,
    |Delta T_c| = (zeta(2) / (2 zeta(3)^(2/3))) N^(-1/3) T_c, carried with its range (item 72). The next order is an
    estimate of order N^(-2/3) ln N, estimated and left uncarried."""
    t0 = critical_temperature_trap(atom_number, omega_bar)
    c = trap_finite_size_coefficient()
    factor = atom_number ** (-1.0 / 3.0)
    value = c.value * factor * t0.value
    low = c.lower * factor * t0.lower
    high = c.upper * factor * t0.upper
    return Quantity.from_ends(value, low, high, KELVIN)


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
