"""The units Tier 17a names.

- hbar, the reduced Planck constant, in J s: h / (2 pi), with h = 6.62607015 x 10^-34 J s exact
  by the SI's definition of the kilogram (SI Brochure, 9th edition, 2019, section 2.3.1). The
  value is binary64; its radius is 2^-50 of the value, which encloses the rounding of h and of
  the division by 2 pi.
"""

TIER = (17, "a")  # the tier that introduced this module

import math

from mathematics.core.quantity import SECOND, Quantity
from mathematics.core.units_energy import JOULE

_PLANCK = 6.62607015e-34  # h, exact
_HBAR_VALUE = _PLANCK / (2.0 * math.pi)
HBAR = Quantity(_HBAR_VALUE, JOULE * SECOND, _HBAR_VALUE * 2.0**-50)
