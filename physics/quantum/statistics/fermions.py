"""Fermions and the white dwarf: the Fermi-Dirac occupation, the degeneracy pressure, and Chandrasekhar's limit
(Fermi 1926; Dirac 1926; Chandrasekhar 1931; Lane 1870, Emden 1907).

Electrons are spin-1/2 fermions: two per cell of volume h^3 in momentum space. Their mean occupation at energy E
is the Fermi-Dirac function f = 1 / (exp((E - mu)/kT) + 1), which is 1/2 at E = mu and tends to a step as T -> 0.
At T = 0 the cells below p_F are full, with n = 2 (4 pi p_F^3 / 3) / h^3, so

    p_F = hbar (3 pi^2 n)^(1/3).

The pressure of a gas is P = (1/3) integral of p v dN, with dN the number of states per unit volume, here
(2 / h^3) 4 pi p^2 dp, and v = p c^2 / E. Over the filled sphere this is P = (8 pi / 3 h^3) integral_0^{p_F}
p^3 v dp, which the two limits evaluate in closed form.

Non-relativistic (v = p / m_e): P = (8 pi / 3 h^3) p_F^5 / (5 m_e) = n p_F^2 / (5 m_e), so

    P_NR = (3 pi^2)^(2/3) hbar^2 n^(5/3) / (5 m_e).

Ultra-relativistic (v = c): P = (8 pi c / 3 h^3) p_F^4 / 4 = n p_F c / 4, so

    P_UR = (3 pi^2)^(1/3) hbar c n^(4/3) / 4.

A white dwarf's electrons are degenerate, at T = 0, with the ions supplying the mass: the mass density is
rho = mu_e m_u n, with mu_e the nucleons per electron and m_u the atomic mass unit (A14d.2).

A polytrope of index n = 3 with P = K rho^(4/3) has mass M = 4 pi omega_3 (K / (pi G))^(3/2) (lane_emden.py), and
with the ultra-relativistic K this gives Chandrasekhar's mass

    M_Ch = (sqrt(3 pi) / 2) (hbar c / G)^(3/2) / (mu_e m_u)^2 * omega_3.

For n = 3/2, the non-relativistic K = (3 pi^2)^(2/3) hbar^2 / (5 m_e (mu_e m_u)^(5/3)) gives the radius
R = xi_1 alpha, alpha^3 = 4 pi omega_(3/2) C^3 / M, C = 5 K / (8 pi G).

Every value these functions return is a binary64 estimate from the constants' nominal values: no range is carried,
so G's relative standard uncertainty 2.2e-5 and the floats' rounding are not in them (audit D1; Sprint 6 makes
M_Ch and R Quantities).
"""

TIER = (14, "d")  # the tier that introduced this module

import math

from physics.gravitation.units import G
from physics.electromagnetism.charge.units import ATOMIC_MASS_UNIT, ELECTRON_MASS, SPEED_OF_LIGHT
from physics.thermodynamics.units import BOLTZMANN
from physics.quantum.statistics.lane_emden import solve_lane_emden
from physics.quantum.statistics.units import HBAR, PLANCK

_H = PLANCK.value
_M_E = ELECTRON_MASS.value
_C = SPEED_OF_LIGHT.value
_K = BOLTZMANN.value
_G = G.value
_THREE_PI_SQUARED = 3 * math.pi**2

# A14d.2: the T = 0 formulas hold while kT is below this fraction of the Fermi energy. At 1e-2 the thermal
# smearing of the occupation is about 1e-2 of the Fermi energy, and the pressure's correction is of order its square.
A14D_2_KT_OVER_FERMI_ENERGY = 1e-2


def fermi_dirac_occupation(energy, mu, t):
    """f(E) = 1 / (exp((E - mu) / kT) + 1): the mean number of electrons in a state of energy E (J), at chemical
    potential mu (J) and temperature t (K). Its value at E = mu is one half, and it tends to a step as t -> 0."""
    if t <= 0.0:
        raise ValueError(f"the Fermi-Dirac occupation needs a positive temperature; got {t}")
    x = (energy - mu) / (_K * t)
    if x > 700.0:  # exp would overflow; the occupation is below 1e-300 here
        return 0.0
    return 1.0 / (math.exp(x) + 1.0)


def fermi_momentum(n):
    """p_F = hbar (3 pi^2 n)^(1/3), in kg m/s, for an electron density n (m^-3): the momentum at the top of the
    filled sphere of section 1 of the module."""
    if n <= 0.0:
        raise ValueError(f"an electron density is positive; got {n}")
    return HBAR * (_THREE_PI_SQUARED * n) ** (1.0 / 3.0)


def _check_degenerate(n, temperature):
    """A14d.2: the T = 0 pressure is the pressure of a degenerate gas only while kT is far below the Fermi energy."""
    if temperature < 0.0:  # A14d.2: a temperature is a kelvin figure at or above zero
        raise ValueError(f"A14d.2: a temperature is at or above zero; got {temperature}")
    fermi_energy = fermi_momentum(n) ** 2 / (2 * _M_E)
    ratio = _K * temperature / fermi_energy
    if ratio >= A14D_2_KT_OVER_FERMI_ENERGY:  # A14d.2
        raise ValueError(
            f"A14d.2: the electrons are degenerate only while kT is below "
            f"{A14D_2_KT_OVER_FERMI_ENERGY} of the Fermi energy; got kT / E_F = {ratio}"
        )


def degeneracy_pressure_nonrelativistic(n, temperature=0.0):
    """P_NR = (3 pi^2)^(2/3) hbar^2 n^(5/3) / (5 m_e), in Pa: the pressure of a non-relativistic degenerate electron
    gas, equal to (2/5) n E_F. A temperature (K) given with it is checked against A14d.2 on the line below."""
    if temperature:
        _check_degenerate(n, temperature)  # A14d.2
    return (_THREE_PI_SQUARED) ** (2.0 / 3.0) * HBAR * HBAR * n ** (5.0 / 3.0) / (5 * _M_E)


def degeneracy_pressure_ultrarelativistic(n, temperature=0.0):
    """P_UR = (3 pi^2)^(1/3) hbar c n^(4/3) / 4, in Pa: the pressure of an ultra-relativistic degenerate gas, n p_F c / 4.
    A temperature (K) given with it is checked against A14d.2 on the line below, as for the non-relativistic formula."""
    if temperature:
        _check_degenerate(n, temperature)  # A14d.2
    return _THREE_PI_SQUARED ** (1.0 / 3.0) * HBAR * _C * n ** (4.0 / 3.0) / 4.0


def fermi_pressure_by_quadrature(n, intervals=4000):
    """P = (8 pi / 3 h^3) integral_0^{p_F} p^3 v dp, with v = p c^2 / E and E = sqrt(p^2 c^2 + m_e^2 c^4), by
    Simpson's rule with `intervals` panels. Both closed forms are its limits as p_F/(m_e c) goes to 0 and to infinity."""
    p_f = fermi_momentum(n)
    mc2 = _M_E * _C * _C  # the rest energy, m_e c^2

    def integrand(p):
        return p**3 * p * _C * _C / math.sqrt(p * p * _C * _C + mc2 * mc2)  # p^3 v, v = p c^2 / E, E^2 = p^2c^2 + (mc^2)^2

    step = p_f / intervals
    total = integrand(0.0) + integrand(p_f)
    for i in range(1, intervals):
        total += (4.0 if i % 2 else 2.0) * integrand(i * step)
    return 8.0 * math.pi / (3.0 * _H**3) * total * step / 3.0


def classical_pressure(n, t):
    """P = n k T, in Pa: a Maxwell-Boltzmann (classical) gas of number density n (m^-3) at temperature t (K)."""
    return n * _K * t


def virial_mean_pressure(mass, radius):
    """The mean pressure a self-gravitating uniform sphere must carry: from the virial theorem, 3 V <P> = |Omega|
    with Omega = -(3/5) G M^2 / R, so <P> = 3 G M^2 / (20 pi R^4), in Pa. The measured radius and mass give it."""
    return 3.0 * _G * mass * mass / (20.0 * math.pi * radius**4)


def chandrasekhar_mass(mu_e):
    """M_Ch = (sqrt(3 pi) / 2) (hbar c / G)^(3/2) / (mu_e m_u)^2 * omega_3, in kg: the mass at which the
    ultra-relativistic degenerate gas can no longer hold itself up (Chandrasekhar 1931). It is computed through the
    n = 3 polytrope with the ultra-relativistic K = (3 pi^2)^(1/3) hbar c / (4 (mu_e m_u)^(4/3)), and omega_3 is
    integrated from Lane's equation."""
    if mu_e <= 0.0:
        raise ValueError(f"mu_e is the nucleons per electron, positive; got {mu_e}")
    _, omega_3, _ = solve_lane_emden(3.0)
    m_unit = mu_e * ATOMIC_MASS_UNIT.value
    k_relativistic = _THREE_PI_SQUARED ** (1.0 / 3.0) * HBAR * _C / (4.0 * m_unit ** (4.0 / 3.0))
    return 4.0 * math.pi * omega_3 * (k_relativistic / (math.pi * _G)) ** 1.5


def nonrelativistic_polytrope_radius(mass, mu_e):
    """The radius, in m, of the n = 3/2 polytrope with the non-relativistic K of degenerate electrons, for a star of
    the given mass (kg). R = xi_1 alpha, with alpha^3 = 4 pi omega C^3 / M and C = (n + 1) K / (4 pi G) = 5 K / (8 pi G).
    The relativistic electrons of a star near M_Ch soften the equation of state, so this radius overstates a real
    star's: the comparison with the measured radius is in the tests and the DATA record."""
    if mass <= 0.0:
        raise ValueError(f"a star's mass is positive; got {mass}")
    xi_1, omega, _ = solve_lane_emden(1.5)
    m_unit = mu_e * ATOMIC_MASS_UNIT.value
    k_nonrelativistic = (_THREE_PI_SQUARED) ** (2.0 / 3.0) * HBAR * HBAR / (5 * _M_E * m_unit ** (5.0 / 3.0))
    c = 2.5 * k_nonrelativistic / (4.0 * math.pi * _G)
    alpha = (4.0 * math.pi * omega * c**3 / mass) ** (1.0 / 3.0)
    return xi_1 * alpha
