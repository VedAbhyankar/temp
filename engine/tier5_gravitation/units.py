"""Tier 5's measured constants: G, and the planets a scene may stand on.

Each measured constant carries three standard uncertainties as its range (A5.2, A0.40).
A planet is given by its G M and its radius (A5.27). The planet does not turn: its sidereal
rate is named so that what its turning would add can be bounded beside a run (A5.27).
Sources: docs/tier_notes/tier5.md, "G, measured", "A planet, given by G M" and re-opening 9.
"""

from engine.tier0_kinematics_scalar.quantity import Dimension, Quantity

SIGMAS = 3  # a measured constant's range: three standard uncertainties either side (A5.2)

G = Quantity(
    6.67430e-11, Dimension(length=3, time=-2, mass=-1), radius=SIGMAS * 0.00015e-11
)  # A5.2

GM = Dimension(length=3, time=-2)  # a gravitational parameter G M, m^3/s^2 (A5.43)
_GM = GM
EARTH_GM = Quantity(3.986004418e14, _GM, radius=SIGMAS * 8e5)  # A5.2
EARTH_RADIUS = Quantity(6371008.8, Dimension(length=1))
# The Moon's G M, 4902.8001 km^3/s^2, sigma 1e-4 km^3/s^2. The GRAIL fields' headers on NASA's
# PDS (grail-l-lgrs-5-rdr-v1, shadr, read 2026-10-08) give GL0660B 4902.80030556 +- 1.1e-5,
# GL0900D 4902.80022214 +- 7.3e-6 (formal sigmas) and GRGM1200A 4902.80012245; DE440 gives
# 4902.800118 (datasets/third_law.py). The solutions differ by up to 1.9e-4, many formal sigmas:
# their scatter, a standard deviation of 9.6e-5 about their mean, is the sigma taken, and the
# range of three sigmas holds all four.
MOON_GM = Quantity(4.9028001e12, _GM, radius=SIGMAS * 1e5)  # A5.2
MOON_RADIUS = Quantity(1737400.0, Dimension(length=1))
PLANETS = {"earth": (EARTH_GM, EARTH_RADIUS), "moon": (MOON_GM, MOON_RADIUS)}
# The Sun's G M, TDB-compatible, 1e10 m^3/s^2 its standard uncertainty: IERS Conventions
# (2010), Technical Note 36, Table 1.1. It raises the solar tide (tides.py, A5.2).
SUN_GM = Quantity(1.32712440041e20, _GM, radius=SIGMAS * 1e10)  # A5.2

_RATE = Dimension(time=-1)  # an angle per second, rad/s: the radian is a ratio of lengths
SIDEREAL_RATES = {
    "earth": Quantity(7.292115e-5, _RATE, radius=1e-11),  # A5.27: left out, bounded
    "moon": Quantity(2.6616995e-6, _RATE, radius=1e-10),  # A5.27: left out, bounded
}
