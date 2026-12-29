"""A self-gravitating ball of ideal gas in hydrostatic equilibrium: a polytrope of index n (Eddington 1926;
Chandrasekhar 1939, ch. IV).

Hydrostatic equilibrium: dP/dr = -rho G M(r) / r^2, with M(r) the mass inside r (Tier 5's G, A5.3). A polytrope
has P = K rho^(1 + 1/n), so with r = alpha xi and rho = rho_c theta^n the equilibrium is Lane's equation, solved
in Tier 14d (lane_emden.py): xi_1 is the surface, omega_n = -xi_1^2 theta'(xi_1). Then

- the mass M = 4 pi alpha^3 rho_c omega_n and the radius R = alpha xi_1 give rho_c / rho_bar = xi_1^3 / (3 omega_n);
- the equilibrium gives alpha^2 = (n + 1) K rho_c^(1/n - 1) / (4 pi G), hence P_c = 4 pi G alpha^2 rho_c^2 / (n + 1);
- the ideal gas, P = rho k T / (mu m_u) (Tier 12's Boltzmann k, the atomic mass unit), gives T_c = mu m_u P_c / (k rho_c).

The mean molecular weight of a fully ionised gas of mass fractions X, Y, Z is 1/mu = 2X + 3Y/4 + Z/2 (each metal
nucleus with its electrons counted as one particle per two nucleons; the masses of H and He taken as 1 and 4 m_u).
A polytrope has one mu throughout: it is a chemically uniform star.

The index n = 0 is the uniform ball, theta = 1 - xi^2/6: xi_1 = sqrt 6 and omega_0 = 2 sqrt 6, so its density ratio is 1
and its central pressure is 3 G M^2 / (8 pi R^4) (the closed form, a test checks it).

Ranges: G's range enters P_c and T_c (both proportional to G); the mass and radius are taken as exact inputs; the
density ratio's range is the Richardson error of omega_n from Tier 14d (xi_1's error is not carried).

A19.1 is checked on its line in ball(): the index lies in [0, 3], and the radiation pressure at the centre is below
RADIATION_LIMIT of the gas pressure there.
"""

TIER = (19, "")  # the tier that introduced this module

import math

from mathematics.core.quantity import DIMENSIONLESS, Quantity
from physics.gravitation.units import G
from physics.thermodynamics.units import BOLTZMANN, DALTON, KELVIN, KILOGRAM_PER_CUBIC_METRE, PASCAL
from physics.quantum.statistics.lane_emden import solve_lane_emden
from physics.quantum.statistics.photons import photon_energy_density

POLYTROPE_LIMIT = 3.0  # A19.1: the indices this tier builds, from the uniform ball (n = 0) to Eddington's (n = 3)
RADIATION_LIMIT = 1e-2  # A19.1: the radiation pressure at the centre, as a share of the gas pressure there

UNIFORM_XI_1 = math.sqrt(6.0)  # n = 0: theta = 1 - xi^2 / 6 vanishes at sqrt 6
UNIFORM_OMEGA = 2.0 * math.sqrt(6.0)  # n = 0: -xi_1^2 theta'(xi_1) = 6 sqrt(6) / 3


def mean_molecular_weight(hydrogen, helium, metals):
    """mu of a fully ionised gas of mass fractions X, Y, Z: 1/mu = 2X + 3Y/4 + Z/2."""
    if min(hydrogen, helium, metals) < 0.0 or abs(hydrogen + helium + metals - 1.0) > 1e-9:
        raise ValueError(f"mass fractions are non-negative and sum to 1, not {hydrogen}, {helium}, {metals}")
    return 1.0 / (2.0 * hydrogen + 0.75 * helium + 0.5 * metals)


class Ball:
    """A ball's structure: its index, mean molecular weight, the Lane-Emden constants, and its central state."""

    __slots__ = (
        "n",
        "mu",
        "xi_1",
        "omega",
        "density_ratio",
        "central_density",
        "central_pressure",
        "central_temperature",
        "radiation_fraction",
    )

    def __init__(self, **fields):
        for name in self.__slots__:
            setattr(self, name, fields[name])


def polytrope_constants(n):
    """(xi_1, omega_n, error) for 0 <= n <= 3: the uniform ball analytically (error 0), else Tier 14d's Lane-Emden."""
    if n == 0:
        return UNIFORM_XI_1, UNIFORM_OMEGA, 0.0
    return solve_lane_emden(n)


def ball(n, mass, radius, mu):
    """The structure of a ball of ideal gas, mass (kg), radius (m) and mean molecular weight mu, in the polytrope of
    index n. Returns a Ball whose central density, pressure and temperature are Quantities (SI)."""
    if not 0.0 <= n <= POLYTROPE_LIMIT:  # A19.1: the index is checked here
        raise ValueError(f"A19.1: a polytrope's index lies in [0, {POLYTROPE_LIMIT:g}] here, not {n}")
    if mass <= 0.0 or radius <= 0.0 or mu <= 0.0:
        raise ValueError("a ball has a positive mass, radius and mean molecular weight")
    xi_1, omega, error = polytrope_constants(n)
    density_ratio = xi_1**3 / (3.0 * omega)
    central_density = density_ratio * 3.0 * mass / (4.0 * math.pi * radius**3)
    alpha = radius / xi_1
    central_pressure = 4.0 * math.pi * G.value * alpha**2 * central_density**2 / (n + 1)
    central_temperature = mu * DALTON.value * central_pressure / (BOLTZMANN.value * central_density)
    # A19.1: the radiation pressure a T^4 / 3 at the centre, as a share of the gas pressure there, is below the limit.
    radiation_fraction = photon_energy_density(Quantity(central_temperature, KELVIN)).value / (
        3.0 * central_pressure
    )
    if radiation_fraction > RADIATION_LIMIT:
        raise ValueError(
            f"A19.1: the radiation pressure at the centre is {radiation_fraction:.3g} of the gas pressure, "
            f"above the limit {RADIATION_LIMIT:g}: the gas is not ideal alone"
        )
    g_share = G.radius / G.value  # G's relative range, carried into P_c and T_c (both proportional to G)
    return Ball(
        n=n,
        mu=mu,
        xi_1=xi_1,
        omega=omega,
        density_ratio=Quantity(density_ratio, DIMENSIONLESS, radius=density_ratio * error / omega),
        central_density=Quantity(central_density, KILOGRAM_PER_CUBIC_METRE),
        central_pressure=Quantity(central_pressure, PASCAL, radius=central_pressure * g_share),
        central_temperature=Quantity(central_temperature, KELVIN, radius=central_temperature * g_share),
        radiation_fraction=radiation_fraction,
    )


def uniform_ball(mass, radius, mu):
    """The uniform-density ball, the polytrope of index 0."""
    return ball(0.0, mass, radius, mu)
