"""The units and constants Tier 12 names: the kelvin, and Boltzmann's and Avogadro's numbers.

The SI of 2019 fixes k and N_A exactly, as it fixes c (A12.11). The mole is a count of
N_A entities, held here as a pure number, so R = N_A k is in J/K for each mole.
"""

from engine.tier0_kinematics_scalar.records import CODATA_2022
from engine.tier0_kinematics_scalar.quantity import (
    DIMENSIONLESS,
    METRE,
    SECOND,
    Dimension,
    Quantity,
    decimal,
)
from engine.tier2_dynamics.units import KILOGRAM, NEWTON
from engine.tier3_energy.units import JOULE

KELVIN = Dimension(temperature=1)  # the SI unit of temperature (A0.42)
JOULE_PER_KELVIN = JOULE / KELVIN  # heat capacity and entropy
BOLTZMANN = decimal("1.380649e-23", JOULE_PER_KELVIN)  # exact (A12.11)
AVOGADRO = decimal("6.02214076e23", DIMENSIONLESS)  # entities in a mole, exact (A12.11)
GAS_CONSTANT = BOLTZMANN * AVOGADRO  # J/K a mole, its range the product's rounding
# The atomic mass constant, CODATA 2018: 1.660 539 066 60(50) x 10^-27 kg, its range three standard
# uncertainties either side, as every measured constant's (A0.40).
DALTON = CODATA_2022["dalton"].range  # CODATA 2022, read from the record (Tier 0)
PASCAL = NEWTON / METRE**2  # a pressure in space
NEWTON_PER_METRE = NEWTON / METRE  # a pressure in a plane: a force per length of wall


def pressure_unit(axes):
    """A pressure's unit with `axes` axes: N/m in a plane, N/m^2 in space (A12.2)."""
    return NEWTON / METRE ** (axes - 1)


PASCAL_SECOND = PASCAL * SECOND  # a viscosity: a stress per rate of shear
KILOGRAM_PER_CUBIC_METRE = KILOGRAM / METRE**3  # a density
