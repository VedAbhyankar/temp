"""The units Tier 11a names, and the constants of electromagnetism, each written once (A11.2).

The ampere is the fourth base dimension (Tier 0's re-opening 7). From it:

- a coulomb, C = A s; a volt, V = W/A = kg m^2/(s^3 A); a volt per metre, V/m = N/C
- a tesla, T = N/(A m) = kg/(s^2 A); a weber, Wb = T m^2; a henry, H = Wb/A
- a farad, F = C/V; an ohm, Ohm = V/A
- an electric dipole moment, C m; a magnetic moment, A m^2

The elementary charge e and the speed of light c are exact since the SI of 2019. The
magnetic constant mu0 is measured: CODATA 2022 gives 1.25663706127(20) x 10^-6 N/A^2,
and its range is three standard uncertainties (A0.40, A5.2). The constants are read from
one record, `records.CODATA_2022` (Tier 0's re-opening 20); CODATA 2018's mu0 stays there
as a historical record. The electric constant is
derived, epsilon0 = 1/(mu0 c^2), and Coulomb's constant k = (mu0/4 pi) c^2, so that
epsilon0 mu0 c^2 = 1 and k = 1/(4 pi epsilon0) hold exactly within the ranges.

Derivation: docs/tier_notes/tier11a.md, "Units and constants".
"""

from engine.tier0_kinematics_scalar.quantity import (
    DIMENSIONLESS,
    METRE,
    METRE_PER_SECOND,
    SECOND,
    Dimension,
    Quantity,
    decimal,
)
from engine.tier0_kinematics_scalar.records import CODATA_2022, CODATA_2022_DEFINED
from engine.tier1_vectors.angles import PI
from engine.tier2_dynamics.units import KILOGRAM, NEWTON
from engine.tier5_gravitation.units import SIGMAS

AMPERE = Dimension(current=1)
COULOMB = AMPERE * SECOND
VOLT = NEWTON * METRE / COULOMB  # a joule per coulomb
VOLT_PER_METRE = VOLT / METRE  # a newton per coulomb: the unit of E
TESLA = NEWTON / (COULOMB * METRE_PER_SECOND)  # the unit of B: F = q v x B
WEBER = TESLA * METRE * METRE
HENRY = WEBER / AMPERE
FARAD = COULOMB / VOLT
OHM = VOLT / AMPERE
TESLA_METRE = TESLA * METRE  # the unit of the vector potential A
COULOMB_METRE = COULOMB * METRE  # an electric dipole moment
AMPERE_METRE_SQUARED = AMPERE * METRE * METRE  # a magnetic moment
AMPERE_METRE = AMPERE * METRE  # a magnetic pole's strength, in a universe with poles
COULOMB_PER_METRE = COULOMB / METRE  # a line charge
COULOMB_PER_SQUARE_METRE = COULOMB / (METRE * METRE)  # a surface charge
COULOMB_PER_CUBIC_METRE = COULOMB / (METRE * METRE * METRE)  # a charge density
COULOMB_PER_KILOGRAM = COULOMB / KILOGRAM
UNITLESS = DIMENSIONLESS

SPEED_OF_LIGHT = CODATA_2022_DEFINED["speed of light"]  # A11.2: exact, SI 2019
ELEMENTARY_CHARGE = CODATA_2022_DEFINED["elementary charge"]  # A11.2: exact, SI 2019
# A11.2: CODATA 2022, measured; each range is three standard uncertainties (A0.40).
MU0 = CODATA_2022["magnetic constant"].range
EPSILON0 = 1.0 / (MU0 * SPEED_OF_LIGHT * SPEED_OF_LIGHT)  # A11.2: derived once, F/m
COULOMB_CONSTANT = MU0 * SPEED_OF_LIGHT * SPEED_OF_LIGHT / (4.0 * PI)  # A11.2: N m^2/C^2
MU0_OVER_4PI = MU0 / (4.0 * PI)  # the factor of Biot-Savart's law, T m/A

# CODATA 2022 (the record above) for the electron, the proton and the dalton; the alpha
# particle's mass is still CODATA 2018's (Tiesinga et al. 2021), not yet read from the record.
ELECTRON_MASS = CODATA_2022["electron mass"].range
PROTON_MASS = CODATA_2022["proton mass"].range
ALPHA_MASS = Quantity(6.6446573357e-27, KILOGRAM, radius=SIGMAS * 0.0000000020e-27)
ATOMIC_MASS_UNIT = CODATA_2022["dalton"].range
