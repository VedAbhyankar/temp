"""Maxwell's measurement of the viscosity of air, and its independence of the pressure.

The tables are copied from the page images of Maxwell's Bakerian Lecture as reprinted in his
Scientific Papers, held by the Internet Archive, and checked by their own columns; the
temperature ratio is read from the same volume's text layer:

- J. C. Maxwell, "On the Viscosity or Internal Friction of Air and other Gases", Philosophical
  Transactions of the Royal Society 156, 249-268 (1866), reprinted in The Scientific Papers
  of James Clerk Maxwell, ed. W. D. Niven, vol. II (Cambridge, 1890), pp. 1-25: Table III and
  Table IV (p. 23), Table V (p. 24), the temperatures (p. 10), the value at 18 C (p. 12).

Table IV gives twelve experiments with one arrangement of discs, in four groups by pressure,
0.50 to 29.90 inches of mercury. For each, L is the observed decrement of the logarithm of
the swing's arc in ten single vibrations, and L' the decrement calculated on the hypothesis
that the viscosity does not depend on the density, at that experiment's temperature. Each
row's L - L' agrees with the printed difference except experiment 80, whose L - L' is +298
and whose printed difference is +279; the L and L' are kept as printed.

The relative residuals (L - L')/L' are repeated readings of one quantity: their standard
deviation, 0.86 percent with 11 degrees of freedom, is each reading's sigma (DATA.md, rule
2). The quantity tested is the change of the residual from the lowest group (0.50 to 0.56
inch) to the highest (28.22 to 29.90 inches): a change in the viscosity would show there,
scaled by the air's share of the decrement, 0.877 (Table III: 297.788 m + 12 K_2 =
0.00511708 with K_2 = 0.0000524).
"""

import math

from mathematics.core.quantity import DIMENSIONLESS, METRE, SECOND
from mathematics.core.units_dynamics import KILOGRAM
from simulation.epistemic.data import Dataset, Source, measured, stated

MAXWELL_1866 = Source(
    "J. C. Maxwell, 'On the Viscosity or Internal Friction of Air and other Gases', Phil. "
    "Trans. R. Soc. 156, 249 (1866); The Scientific Papers of James Clerk Maxwell, vol. II "
    "(Cambridge, 1890), pp. 1-25",
    where="Tables III to V, pp. 23-24 of the Scientific Papers",
    url="https://archive.org/details/scientificpapers02maxwuoft",
)

# Table IV: experiment, absolute temperature (461 + theta, Fahrenheit), pressure in inches of
# mercury, L' calculated, L observed.
TABLE_IV = (
    (62, 529.0, 0.55, 0.15719, 0.15886),
    (77, 516.0, 0.50, 0.15378, 0.15260),
    (80, 527.0, 0.56, 0.15648, 0.15946),
    (63, 527.5, 5.57, 0.15680, 0.15628),
    (64, 535.0, 5.97, 0.15875, 0.15838),
    (81, 516.0, 5.52, 0.15379, 0.15389),
    (65, 524.0, 25.58, 0.15555, 0.15422),
    (71, 513.0, 19.87, 0.15299, 0.15144),
    (72, 514.5, 20.31, 0.15338, 0.15269),
    (75, 517.0, 29.90, 0.15398, 0.15377),
    (76, 512.5, 29.76, 0.15280, 0.15146),
    (79, 521.0, 28.22, 0.15502, 0.15510),
)
AIR_SHARE = 1.0 - 12 * 0.0000524 / 0.00511708  # Table III: the air's share of the decrement


def residuals():
    """Each experiment's (L - L') / L'."""
    return [(observed - calculated) / calculated for *_, calculated, observed in TABLE_IV]


def pressure_change():
    """The relative change of the viscosity from the lowest group of pressures to the highest,
    and its standard error from the twelve residuals' scatter, as decimal texts."""
    found = residuals()
    mean = math.fsum(found) / len(found)
    spread = math.sqrt(math.fsum((r - mean) ** 2 for r in found) / (len(found) - 1))
    low, high = found[:3], found[-3:]
    change = (math.fsum(high) / 3 - math.fsum(low) / 3) / AIR_SHARE
    error = spread * math.sqrt(2.0 / 3.0) / AIR_SHARE
    return f"{change:.4f}", f"{error:.4f}"


def pressure_ratio():
    """The highest group's mean pressure over the lowest's: 29.29 / 0.537 = 54.6."""
    low = math.fsum(row[2] for row in TABLE_IV[:3]) / 3
    high = math.fsum(row[2] for row in TABLE_IV[-3:]) / 3
    return high / low


_CHANGE, _ERROR = pressure_change()
PASCAL_SECOND = KILOGRAM / (METRE * SECOND)

TRANSPORT = Dataset(
    "TRANSPORT",
    "Maxwell's viscosity of air, the same at every pressure",
    MAXWELL_1866,
    [
        measured(
            "relative change of air's viscosity from 0.54 to 29.3 inches of mercury",
            _CHANGE,
            _ERROR,
            DIMENSIONLESS,
            MAXWELL_1866,
            note="Table IV, p. 23: the mean of (L - L')/L' at 28.22 to 29.90 inches less its "
            "mean at 0.50 to 0.56 inch, over the air's share 0.877 of the decrement; sigma "
            "from the twelve residuals' standard deviation, 0.86 percent, times sqrt(2/3)",
        ),
        measured(
            "viscosity of dry air at 0 C",
            "1.878e-5",
            "0.0068e-5",
            PASCAL_SECOND,
            MAXWELL_1866,
            kind="probable",
            note="Table V, p. 24: mu = 0.01878 (1 + 0.00365 theta) in metre, gramme and "
            "second, that is 1.878e-5 kg/(m s) at 0 C; probable error 0.36 percent (Table "
            "III, p. 23), converted as sigma = PE / 0.6745",
        ),
        stated(
            "ratio of air's viscosity at 185 F to that at 51 F",
            "1.2624",
            DIMENSIONLESS,
            MAXWELL_1866,
            note="p. 10, the ratio of absolute temperatures being 1.2605; Maxwell read it as "
            "viscosity in proportion to the absolute temperature",
        ),
    ],
    note="Tables III to V read from the page images of the Scientific Papers, vol. II, pp. "
    "23-24; the temperature ratio from the same volume's text layer, p. 10.",
)
