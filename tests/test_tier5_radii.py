"""Tier 5's radii from their sources (tier5_pass P6): GRS80's defining parameters, Earth's mean radius
R1 computed from them, and the Earth's sidereal rate bounded by its printed digits.

The GRS80 figures are IERS Conventions (2010), Table 1.2, which cites Moritz (2000), J. Geod. 74(1),
128 to 162. Its parameters are defining (the 1/f figure is printed to 1e-9): R1 = (2a + b)/3 with
b = a (1 - f) is a function of them, and the test holds the exact rational value.
"""

import math
from fractions import Fraction

from engine.tier0_kinematics_scalar import records
from engine.tier5_gravitation import units


def test_the_grs80_defining_parameters_are_iers_table_1_2_as_printed():
    grs80 = records.GRS80
    assert grs80["equatorial radius"].value.value == 6378137.0  # m, exact by definition
    assert grs80["inverse flattening"].value.value == 298.257222101
    assert grs80["geocentric GM"].value.value == 3.986005e14
    assert grs80["J2"].value.value == 1.08263e-3
    assert grs80["angular velocity"].value.value == 7.292115e-5
    assert "Moritz" in grs80["equatorial radius"].source.citation
    assert "Table 1.2" in grs80["equatorial radius"].source.where


def test_earth_radius_is_the_mean_radius_r1_computed_from_a_and_f_to_its_own_rounding():
    a = Fraction(6378137)
    inverse_f = Fraction("298.257222101")
    b = a * (1 - 1 / inverse_f)  # the polar radius from a and the flattening
    exact = (2 * a + b) / 3  # the mean radius R1 of GRS80, as a rational number
    assert abs(units.EARTH_RADIUS.value - float(exact)) <= 2 * math.ulp(float(exact))
    assert units.EARTH_RADIUS.radius <= 2 * math.ulp(float(exact))  # defined: rounding only
    assert units.EARTH_RADIUS.radius > 0.0  # the rounding is carried in the range


def test_the_earths_sidereal_rate_is_bounded_by_its_printed_last_digit():
    rate = units.SIDEREAL_RATES["earth"]
    assert rate.value == 7.292115e-5  # GRS80's nominal mean angular velocity, rad/s (Table 1.2)
    # half a unit of the last printed digit, 5e-12, and two outward steps of the value
    assert 5.0e-12 <= rate.radius <= 5.0e-12 + 2 * math.ulp(rate.value)
