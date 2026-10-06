"""Tier 5's measured constants: G, and the planets a scene may stand on.

Each measured constant carries three standard uncertainties as its range (A5.2, A0.40).
A planet is given by its G M and its radius (A5.27). Sources: docs/tier_notes/tier5.md,
"G, measured" and "A planet, given by G M".
"""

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
