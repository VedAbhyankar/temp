"""Tier 18a's constants: the astronomical unit, the parsec and the megaparsec, defined exactly by the IAU.

The astronomical unit is 149 597 870 700 m exactly (IAU 2012 Resolution B2). The parsec is 648000 / pi
astronomical units exactly (IAU 2015 Resolution B2, its note), so it is irrational but exact in its
definition; binary64 stores it to a relative error of about 1e-16 (A0.7). Both are restated in Prsa et
al., 'Nominal values for selected solar and planetary quantities: IAU 2015 Resolution B3', AJ 152, 41 (2016),
arXiv:1605.09788, section 1 and its notes. The Julian year is 365.25 days, as the IAU defines the day.
"""

TIER = (18, "a")  # the tier that introduced this module

import math

ASTRONOMICAL_UNIT_M = 149597870700.0  # IAU 2012 B2, exact
PARSEC_M = 648000.0 / math.pi * ASTRONOMICAL_UNIT_M  # IAU 2015 B2 note, exact in definition
MEGAPARSEC_M = 1.0e6 * PARSEC_M
JULIAN_YEAR_S = 365.25 * 86400.0
# one (km/s)/Mpc, in inverse seconds: 1000 m/s over one megaparsec
INVERSE_SECONDS_PER_KM_S_PER_MPC = 1000.0 / MEGAPARSEC_M
# one megaparsec per (km/s), in gigayears: the age unit of H0^-1
GYR_PER_INVERSE_HUBBLE = MEGAPARSEC_M / 1000.0 / JULIAN_YEAR_S / 1.0e9
