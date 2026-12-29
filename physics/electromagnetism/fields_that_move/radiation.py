"""Radiation: Larmor's power, the oscillating dipole's pattern and power, and the size of the
radiation reaction the engine leaves out (A11.46).

From the 1/R term of Lienard and Wiechert's field, the energy flux through a sphere far
away is the same at every radius: the energy leaves for good. Summed over directions,

    P = q^2 a^2 / (6 pi eps0 c^3)                         (Larmor, 1897),

and for a dipole p0 cos(omega t), averaged over a period,

    <P> = p0^2 omega^4 / (12 pi eps0 c^3),
    <S> = mu0 p0^2 omega^4 sin^2(theta) / (32 pi^2 c R^2)  in the far zone, R >> c / omega.

Every function takes and returns the engine's quantities with their units. Derivation:
docs/notes/tier_notes/tier11c.md, "A kink that runs away".
"""

TIER = (11, "c")  # the tier that introduced this module

from mathematics.core.quantity import DIMENSIONLESS, require
from mathematics.special.angles import PI
from physics.electromagnetism.fields_that_move import units
from physics.electromagnetism.fields_that_move.units import C, EPSILON0, MU0

COULOMB_METRE = units.COULOMB_METRE  # a dipole moment, Tier 11a's


def larmor_power(q, a):
    """The power radiated by a charge q with acceleration of size a, slower than light."""
    require(q, units.COULOMB, "a charge")
    return q * q * a * a / (6.0 * PI * EPSILON0 * C * C * C)


def dipole_power(p0, omega):
    """The mean power of a dipole p0 cos(omega t): p0^2 omega^4 / (12 pi eps0 c^3)."""
    require(p0, COULOMB_METRE, "a dipole moment")
    w2 = omega * omega
    return p0 * p0 * w2 * w2 / (12.0 * PI * EPSILON0 * C * C * C)


def dipole_intensity(p0, omega, distance, sin_theta):
    """The mean energy flux in the far zone at `distance`, at angle theta to the dipole:
    mu0 p0^2 omega^4 sin^2 theta / (32 pi^2 c R^2). Zero along the dipole, largest across."""
    require(sin_theta, DIMENSIONLESS, "the sine of an angle")
    w2 = omega * omega
    return MU0 * p0 * p0 * w2 * w2 * sin_theta * sin_theta / (32.0 * PI * PI * C * distance**2)


def far_zone(omega):
    """The distance c / omega = lambda / (2 pi) beyond which the 1/R radiation outgrows the
    near field."""
    return C / omega


def radiation_reaction_time(q, mass):
    """tau0 = 2 k q^2 / (3 m c^3) = q^2 / (6 pi eps0 m c^3): the time in which a charge's own
    radiation would take its energy, where the engine leaves the reaction out (A11.46). The
    fraction of its energy lost per radian of a motion at angular frequency omega is tau0
    omega."""
    return q * q / (6.0 * PI * EPSILON0 * mass * C * C * C)


def radiation_reaction_fraction(q, mass, omega):
    """tau0 omega: the share of a charge's energy its radiation would take per radian of
    its motion, which the engine does not take (A11.46)."""
    return radiation_reaction_time(q, mass) * omega
