"""The Hulse-Taylor binary pulsar PSR B1913+16: its measured masses, period and eccentricity, and
the intrinsic period derivative, after the Galactic correction, that the prediction is set against.

Sources, all from Weisberg and Huang, "Relativistic Measurements from Timing the Binary Pulsar
PSR B1913+16", arXiv:1606.02744 (read 2026-10-12), published as ApJ 829, 55 (2016),
doi:10.3847/0004-637X/829/1/55 (Crossref, 2026-10-12): the masses 1.438 ± 0.001 and
1.390 ± 0.001 solar masses (abstract, Section 5); P_b = 0.322997448918(3) d and e = 0.6171340(4)
(Table 2); the periastron advance ω̇ = 4.226585(4) deg/yr and the Einstein delay γ = 0.004307(4) s
(Table 2; the table's column says ms, and 0.004307 s = 4.307 ms is the value that gives the printed
masses); the intrinsic period derivative (-2.398 ± 0.004) × 10⁻¹² (Section 4.1, eq. 15).
Each range is three standard uncertainties either side (A0.40), as Tier 5's constants are.
"""

import math

from engine.tier0_kinematics_scalar.quantity import DIMENSIONLESS, SECOND, Quantity
from engine.tier5_gravitation.units import SIGMAS

DAY = 86400.0  # s, exact: a day of 86 400 SI seconds
YEAR = 365.25 * DAY  # s, exact: the Julian year of pulsar timing

MASS_PULSAR = Quantity(1.438, DIMENSIONLESS, radius=SIGMAS * 0.001)  # solar masses, Weisberg 2016
MASS_COMPANION = Quantity(1.390, DIMENSIONLESS, radius=SIGMAS * 0.001)  # solar masses
PERIOD = Quantity(0.322997448918 * DAY, SECOND, radius=SIGMAS * 3e-12 * DAY)  # P_b, Table 2
ECCENTRICITY = Quantity(0.6171340, DIMENSIONLESS, radius=SIGMAS * 4e-7)  # e, Table 2
# The intrinsic period derivative, Galactic term removed (Section 4.1, eq. 15): dimensionless s/s.
OBSERVED_INTRINSIC = Quantity(-2.398e-12, DIMENSIONLESS, radius=SIGMAS * 0.004e-12)
# The post-Keplerian ω̇ and γ (Table 2), from which the masses follow (A15d.2).
_DEG_PER_YEAR = math.pi / 180.0 / YEAR  # rad/s per deg/yr
ADVANCE = Quantity(  # ω̇, rad/s
    4.226585 * _DEG_PER_YEAR, DIMENSIONLESS / SECOND, radius=SIGMAS * 4e-6 * _DEG_PER_YEAR
)
EINSTEIN_DELAY = Quantity(0.004307, SECOND, radius=SIGMAS * 4e-6)  # γ, s
