"""The Sun's constants, for Tier 19: the IAU 2015 nominal GM, R and L, and the Sun's mass as GM over G.

The three nominal values are conversion constants, exact by definition (Prsa et al. 2016, Table 1; the record in
simulation/datasets/sun.py). The mass is GM / G with G measured (A5.2), so its range is G's relative range.

The composition is the standard solar model's (Bahcall, Pinsonneault and Basu 2001, Table 5, row "Standard"): the
helium and heavy-element mass fractions of the zero-age model, Y_init and Z_init, and of the present centre, Y_c and
Z_c; each hydrogen fraction is X = 1 - Y - Z. A model's values, printed without uncertainty.
"""

TIER = (19, "")  # the tier that introduced this module

from physics.gravitation.units import G

SOLAR_GM = 1.3271244e20  # m^3 s^-2: (GM)_sun^N, IAU 2015, exact by definition
SOLAR_MASS = SOLAR_GM / G.value  # kg: the Sun's GM over Tier 5's G, an estimate: G's 2.2e-5 not carried
SOLAR_RADIUS = 6.957e8  # m: R_sun^N, IAU 2015, exact by definition
SOLAR_LUMINOSITY = 3.828e26  # W: L_sun^N, IAU 2015, exact by definition
SOLAR_INITIAL_HELIUM = 0.2735  # Y_init, the zero-age model's helium mass fraction (BP2001, Table 5)
SOLAR_INITIAL_METALS = 0.0188  # Z_init, the zero-age model's heavy-element mass fraction (BP2001, Table 5)
SOLAR_INITIAL_HYDROGEN = 1.0 - SOLAR_INITIAL_HELIUM - SOLAR_INITIAL_METALS  # X_init = 0.7077
SOLAR_CENTRAL_HELIUM = 0.6405  # Y_c, the present centre's helium mass fraction (BP2001, Table 5)
SOLAR_CENTRAL_METALS = 0.0198  # Z_c, the present centre's heavy-element mass fraction (BP2001, Table 5)
SOLAR_CENTRAL_HYDROGEN = 1.0 - SOLAR_CENTRAL_HELIUM - SOLAR_CENTRAL_METALS  # X_c = 0.3397, depleted by burning
