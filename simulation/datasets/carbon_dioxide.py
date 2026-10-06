"""Carbon dioxide's critical point and vapour pressures, against which van der Waals's
equation is set; and Andrews's critical temperature of 1869, where the story begins.

Span and Wagner's reference equation of 1996 gives the critical temperature, pressure and
density with their uncertainties, read here as one standard deviation. The vapour pressures
at 0, 10 and 20 degrees Celsius are their equation's values as the refrigeration tables of
carbon dioxide (R744) print them, with no uncertainty: statements. Andrews's 30.92 degrees
Celsius is printed with none either.
"""

from engine.tier0_kinematics_scalar.quantity import METRE, decimal
from engine.tier2_dynamics.units import KILOGRAM
from engine.tier12_thermodynamics.units import KELVIN, PASCAL
from simulation.data import Dataset, Source, measured, stated

SPAN_WAGNER = Source(
    "R. Span and W. Wagner, 'A new equation of state for carbon dioxide covering the fluid "
    "region from the triple-point temperature to 1100 K at pressures up to 800 MPa', "
    "Journal of Physical and Chemical Reference Data 25, 1509-1596 (1996)",
    where="section 3.1, the critical parameters: T_c = 304.1282 K +- 0.015 K, "
    "p_c = 7.3773 MPa +- 0.0030 MPa, rho_c = 467.6 kg/m^3 +- 0.6 kg/m^3; and the saturation "
    "table of the appendix",
    url="https://doi.org/10.1063/1.555991",
)
ANDREWS = Source(
    "T. Andrews, 'The Bakerian Lecture: On the continuity of the gaseous and liquid states "
    "of matter', Philosophical Transactions of the Royal Society 159, 575-590 (1869)",
    where="the critical point of carbonic acid, 30.92 degrees Celsius",
    url="https://doi.org/10.1098/rstl.1869.0021",
)
MOLAR_MASS = decimal("0.0440095", KILOGRAM)  # kg a mole, IUPAC atomic weights, C + 2 O
ZERO_CELSIUS = decimal("273.15", KELVIN)

CARBON_DIOXIDE = Dataset(
    "CARBON_DIOXIDE",
    "Carbon dioxide's critical point and vapour pressures",
    SPAN_WAGNER,
    [
        measured("critical temperature", "304.1282", "0.015", KELVIN, SPAN_WAGNER),
        measured("critical pressure", "7.3773e6", "0.0030e6", PASCAL, SPAN_WAGNER),
        measured("critical density", "467.6", "0.6", KILOGRAM / METRE**3, SPAN_WAGNER),
        stated("vapour pressure at 0 C", "3.4851e6", PASCAL, SPAN_WAGNER),
        stated("vapour pressure at 10 C", "4.5022e6", PASCAL, SPAN_WAGNER),
        stated("vapour pressure at 20 C", "5.7291e6", PASCAL, SPAN_WAGNER),
        stated("Andrews's critical temperature, in degrees C", "30.92", KELVIN, ANDREWS,
               "a temperature difference from 0 degrees C"),  # fmt: skip
    ],
    note="Critical parameters with their stated uncertainties; vapour pressures and Andrews's "
    "figure as statements.",
)
