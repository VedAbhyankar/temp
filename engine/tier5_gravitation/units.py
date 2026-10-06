"""The constant Tier 5 names: G, Newton's constant of gravitation, CODATA
2018's 6.67430e-11 m^3 kg^-1 s^-2. Each measured constant here carries three
standard uncertainties as its range, the project's convention for a measurement
(A5.2, A0.40): for G, 3 x 0.00015e-11.

And the planets a scene may stand on (A5.27). A planet's pull is G M / r^2, but G
and M are each known far less well than their product: the geocentric constant
G M of the Earth is measured from satellites' orbits to two parts in a billion,
3.986004418e14 m^3/s^2, standard uncertainty 8e5 (IERS Conventions 2010, table 1.1), where G
alone is known to 22 parts per million. So a planet is given by G M and its
radius. The Earth's is its mean radius R1 = 6 371 008.8 m (Moritz, Geodetic
Reference System 1980), a sphere of the Earth's volume; the real Earth is
flattened by 21 km at the poles, and the sphere is a model, exact by choice. The
Moon's G M is 4.9028001e12 m^3/s^2, uncertainty 1e5 (GRAIL), its mean radius 1 737 400 m.

The planet does not turn (A5.27): each one's sidereal rate is named here so that what its
turning would add can be bounded beside a run. The Earth's is 7.292115e-5 rad/s, IERS
Conventions (2010) table 1.1's nominal mean rate; its range, 1e-11 rad/s, holds 2 pi over
the sidereal day of 86 164.0905 s and the day's length varying by a few milliseconds. The
Moon turns once in its sidereal month, 27.321661 days, its face locked to the Earth:
2.6616995e-6 rad/s, its range 1e-10 rad/s."""

from engine.tier0_kinematics_scalar.quantity import Dimension, Quantity

SIGMAS = 3  # a measured constant's range: three standard uncertainties either side (A5.2)

G = Quantity(
    6.67430e-11, Dimension(length=3, time=-2, mass=-1), radius=SIGMAS * 0.00015e-11
)  # A5.2

_GM = Dimension(length=3, time=-2)
EARTH_GM = Quantity(3.986004418e14, _GM, radius=SIGMAS * 8e5)  # A5.2
EARTH_RADIUS = Quantity(6371008.8, Dimension(length=1))
MOON_GM = Quantity(4.9028001e12, _GM, radius=SIGMAS * 1e5)  # A5.2
MOON_RADIUS = Quantity(1737400.0, Dimension(length=1))
PLANETS = {"earth": (EARTH_GM, EARTH_RADIUS), "moon": (MOON_GM, MOON_RADIUS)}

_RATE = Dimension(time=-1)  # an angle per second, rad/s: the radian is a ratio of lengths
SIDEREAL_RATES = {
    "earth": Quantity(7.292115e-5, _RATE, radius=1e-11),  # A5.27: left out, bounded
    "moon": Quantity(2.6616995e-6, _RATE, radius=1e-10),  # A5.27: left out, bounded
}
