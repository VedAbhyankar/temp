"""Tier 5's measured constants: G, and the planets a scene may stand on.

Each measured constant carries three standard uncertainties as its range (A5.2, A0.40).
A planet is given by its G M and its radius (A5.27), and the Earth also by its J2 (A5.46). Its
sidereal rate bounds what its turning would add beside a run on a still planet (A5.27), and
turns a centred planet that the scene asks to turn (A5.45).
Sources: docs/tier_notes/tier5.md, "G, measured", "A planet, given by G M" and re-opening 9.
"""

from engine.tier0_kinematics_scalar.quantity import DIMENSIONLESS, Dimension, Quantity, quoted
from engine.tier0_kinematics_scalar.records import (
    CODATA_2022,
    DE440_GM,
    JUP365_GALILEAN_GM,
    JUP365_GALILEAN_GM,
    DE440_MERCURY_GM,
    DE440_SUN_GM,
    GRS80,
    IERS_2010_TABLE_1_1,
    tt_compatible,
)

SIGMAS = 3  # a measured constant's range: three standard uncertainties either side (A5.2)

# A5.2: CODATA 2022, from the record (Tier 0's re-opening 20); the range is three sigmas
G = Quantity(
    CODATA_2022["gravitational constant"].value.value,
    Dimension(length=3, time=-2, mass=-1),
    radius=SIGMAS * CODATA_2022["gravitational constant"].sigma.value,
)

GM = Dimension(length=3, time=-2)  # a gravitational parameter G M, m^3/s^2 (A5.43)
_GM = GM
# A5.2: a geocentric scene's GM is the TT-compatible figure of IERS Table 1.1's TCG value
# (records.tt_compatible; item 107): GM_TT = GM_TCG (1 - L_G). Its range is its own three sigmas.
EARTH_GM_TCG = IERS_2010_TABLE_1_1["GM of the Earth, TCG-compatible"]
EARTH_GM = tt_compatible(EARTH_GM_TCG).range
# A5.27: the mean radius R1 of GRS80, (2a + b)/3, computed from GRS80's a and 1/f (Table 1.2)
def mean_radius(equatorial, inverse_flattening):
    """R1 = (2a + b)/3 with b = a (1 - f) the polar radius, f = 1/(1/f): Quantity arithmetic."""
    one = Quantity(1.0, DIMENSIONLESS)
    polar = equatorial * (one - one / inverse_flattening)
    return (equatorial * 2.0 + polar) / 3.0


EARTH_RADIUS = mean_radius(GRS80["equatorial radius"].value, GRS80["inverse flattening"].value)
# The Moon's G M, 4902.8001 km^3/s^2, sigma 1e-4 km^3/s^2. The GRAIL fields' headers on NASA's
# PDS (grail-l-lgrs-5-rdr-v1, shadr, read 2026-10-08) give GL0660B 4902.80030556 +- 1.1e-5,
# GL0900D 4902.80022214 +- 7.3e-6 (formal sigmas) and GRGM1200A 4902.80012245; DE440 gives
# 4902.800118 (datasets/third_law.py). The solutions differ by up to 1.9e-4, many formal sigmas:
# their scatter, a standard deviation of 9.6e-5 about their mean, is the sigma taken, and the
# range of three sigmas holds all four.
MOON_GM = Quantity(4.9028001e12, _GM, radius=SIGMAS * 1e5)  # A5.2
MOON_RADIUS = Quantity(1737400.0, Dimension(length=1))
# A5.43: each planet is given by its G M (DE440, TDB-compatible, the page prints no sigma).
MERCURY_GM = DE440_MERCURY_GM.value
VENUS_GM = DE440_GM["Venus"].value
MARS_GM = DE440_GM["Mars"].value  # the Mars system
JUPITER_GM = DE440_GM["Jupiter"].value  # the Jupiter system, its satellites included
SATURN_GM = DE440_GM["Saturn"].value  # the Saturn system
URANUS_GM = DE440_GM["Uranus"].value  # the Uranus system
NEPTUNE_GM = DE440_GM["Neptune"].value  # the Neptune system
PLUTO_GM = DE440_GM["Pluto"].value  # the Pluto system
PLANETS = {"earth": (EARTH_GM, EARTH_RADIUS), "moon": (MOON_GM, MOON_RADIUS)}
# The Earth-Moon barycentre's G M: the sum of the Earth's and the Moon's (A5.43).
EARTH_MOON_GM = EARTH_GM + MOON_GM
# The Galilean satellites' G M, JUP365, with its sigma (records.JUP365_GALILEAN_GM).
IO_GM = JUP365_GALILEAN_GM["Io"].range
EUROPA_GM = JUP365_GALILEAN_GM["Europa"].range
GANYMEDE_GM = JUP365_GALILEAN_GM["Ganymede"].range
CALLISTO_GM = JUP365_GALILEAN_GM["Callisto"].range
# The Galilean satellites' G M, JUP365, with its sigma (records.JUP365_GALILEAN_GM).
IO_GM = JUP365_GALILEAN_GM["Io"].range
EUROPA_GM = JUP365_GALILEAN_GM["Europa"].range
GANYMEDE_GM = JUP365_GALILEAN_GM["Ganymede"].range
CALLISTO_GM = JUP365_GALILEAN_GM["Callisto"].range
# The Sun's G M, 1.32712440041e20 m^3/s^2, is DE440's TDB-compatible value (records.DE440_SUN_GM,
# which prints no uncertainty). Its radius, 1e10 m^3/s^2, is IERS Table 1.1's sigma for the
# TCB-compatible GM_Sun 1.32712442099e20 (records.IERS_2010_TABLE_1_1): a different time scale,
# 2.1e11 m^3/s^2 away, so the radius bounds the TDB value only as a convention. It raises the
# solar tide (tides.py, A5.2).
SUN_GM = Quantity(1.32712440041e20, _GM, radius=SIGMAS * 1e10)  # A5.2

_RATE = Dimension(time=-1)  # an angle per second, rad/s: the radian is a ratio of lengths
SIDEREAL_RATES = {
    "earth": quoted("7.292115e-5", _RATE),  # A5.27: GRS80's nominal rate, half its last digit
    "moon": Quantity(2.6616995e-6, _RATE, radius=1e-10),  # A5.27: left out, bounded
}

# The Earth's oblateness to degree 2 (A5.46): J2 and the radius it is referred to, the
# equatorial radius a_E, both from the IERS Conventions (2010), Technical Note 36, Table 1.1:
# J2 = 1.0826359e-3, sigma 1e-10 (zero-tide), a_E = 6378136.6 m, sigma 0.1 m. EGM2008's
# C20 = -4.84165143790815e-4 (tide-free; Pavlis et al., J. Geophys. Res. 117, B04406, 2012)
# gives J2 = -sqrt(5) C20 = 1.08262982e-3, 6e-9 from IERS's: the permanent tide's convention,
# 60 of IERS's sigmas and 6 parts in a million of J2, far below any effect a run reads. J2 is
# referred to a_E, and the planet's sphere is drawn with the mean radius: the series
# Phi = -(G M/r)[1 - J2 (a_E/r)^2 P2(sin phi)] is defined with a_E (Heiskanen and Moritz,
# Physical Geodesy, 1967, section 2-9). The Moon's J2 waits for GRAIL's coefficients
# (docs/sources/TO_READ.md).
_J2_RECORD = IERS_2010_TABLE_1_1["J2 of the Earth, zero tide"]
EARTH_J2 = Quantity(_J2_RECORD.value.value, DIMENSIONLESS, radius=SIGMAS * _J2_RECORD.sigma.value)  # A5.46
_RADIUS_RECORD = IERS_2010_TABLE_1_1["equatorial radius of the Earth, zero tide"]
EARTH_EQUATORIAL_RADIUS = Quantity(
    _RADIUS_RECORD.value.value, Dimension(length=1), radius=SIGMAS * _RADIUS_RECORD.sigma.value
)  # A5.46
OBLATENESS = {"earth": (EARTH_J2, EARTH_EQUATORIAL_RADIUS)}  # A5.46: degree 2, by planet
