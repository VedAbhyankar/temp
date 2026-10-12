"""The Sun's constants, for Tier 19: the IAU 2015 nominal GM, R and L, and the Sun's mass as GM over G.

The three nominal values are conversion constants, exact by definition (Prsa et al. 2016, Table 1; the record in
simulation/datasets/sun.py). The mass is GM / G with G measured (A5.2), so its range is G's relative range.
"""

from engine.tier5_gravitation.units import G

SOLAR_GM = 1.3271244e20  # m^3 s^-2: (GM)_sun^N, IAU 2015, exact by definition
SOLAR_MASS = SOLAR_GM / G.value  # kg: the Sun's GM over Tier 5's G
SOLAR_RADIUS = 6.957e8  # m: R_sun^N, IAU 2015, exact by definition
SOLAR_LUMINOSITY = 3.828e26  # W: L_sun^N, IAU 2015, exact by definition
SOLAR_MEAN_MOLECULAR_WEIGHT = 0.6  # a fully ionised gas of solar composition, as the brief takes it
