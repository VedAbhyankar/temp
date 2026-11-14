"""The constants the engine reads come from one CODATA 2022 record (owner's item 97 (1)).

The figures are those the NIST CODATA pages print, fetched for this record: Value?mu0,
Value?me, Value?mp, Value?ukg and Value?alph, and the three SI defining constants. The
record is Tier 0's (re-opening 20); Tier 11a reads its magnetic constant and masses.
"""

import math

import pytest

from engine.tier0_kinematics_scalar import records
from engine.tier11a_charge import units
from engine.tier12_thermodynamics import units as tier12_units


def test_mu0_sigma_equals_codata_2022s_as_fetched():
    mu0 = records.CODATA_2022["magnetic constant"]
    assert mu0.value.value == 1.25663706127e-6  # 1.256 637 061 27(20) x 10^-6 N A^-2
    assert mu0.sigma.value == 2.0e-16  # 0.000 000 000 20 x 10^-6 N A^-2, as printed
    assert mu0.source.url.endswith("Value?mu0")
    assert units.MU0.value == mu0.value.value
    assert abs(units.MU0.radius / 3.0 - 2.0e-16) < 1e-19  # three standard uncertainties
    assert "2022" in mu0.source.citation and "025002" in mu0.source.citation
    assert records.CODATA_2022["dalton"].source.url.endswith("Value?ukg")  # Value?ukm is no page


def test_the_masses_and_the_dalton_are_codata_2022s_as_fetched():
    assert records.CODATA_2022["electron mass"].sigma.value == 2.8e-40  # 9.109 383 7139(28)e-31
    assert units.ELECTRON_MASS.value == 9.1093837139e-31
    assert units.PROTON_MASS.value == 1.67262192595e-27
    assert units.ATOMIC_MASS_UNIT.value == 1.66053906892e-27
    assert records.CODATA_2022["proton mass"].sigma.value == 5.2e-37
    assert records.CODATA_2022["dalton"].sigma.value == 5.2e-37
    assert records.CODATA_2022["fine-structure constant"].value.value == 7.2973525643e-3
    assert records.CODATA_2022["fine-structure constant"].sigma.value == 1.1e-12


def test_tier_12s_dalton_is_the_codata_2022_dalton_from_the_record():
    assert tier12_units.DALTON.value == 1.66053906892e-27  # 2018's 1.66053906660e-27 is retired here
    assert tier12_units.DALTON.value == records.CODATA_2022["dalton"].value.value


def test_the_alpha_particle_mass_is_codata_2022s_from_the_record():
    alpha = records.CODATA_2022["alpha particle mass"]
    assert alpha.value.value == 6.6446573450e-27  # NIST 2022 table: 6.644 657 3450 e-27 kg
    assert alpha.sigma.value == 2.1e-36  # 0.000 000 0021 e-27 kg, as printed
    assert units.ALPHA_MASS.value == 6.6446573450e-27
    assert "allascii" in alpha.source.url


def test_newtons_gravitational_constant_is_codata_2022s_from_the_record():
    from engine.tier5_gravitation import units as tier5_units

    big_g = records.CODATA_2022["gravitational constant"]
    assert big_g.value.value == 6.67430e-11  # NIST 2022 table: 6.674 30 e-11 m^3 kg^-1 s^-2
    assert big_g.sigma.value == 1.5e-15  # 0.000 15 e-11, as printed
    assert "allascii" in big_g.source.url
    assert tier5_units.G.value == big_g.value.value
    # three standard uncertainties (A5.2), to two ulps of G: the radius rounds outward past its value
    assert abs(tier5_units.G.radius - 3 * big_g.sigma.value) <= 2 * math.ulp(6.67430e-11)


def test_the_iers_table_1_1_figures_are_records_with_their_time_scales():
    from engine.tier5_gravitation import units as tier5_units

    table = records.IERS_2010_TABLE_1_1
    gm_earth = table["GM of the Earth, TCG-compatible"]
    assert gm_earth.value.value == 3.986004418e14 and gm_earth.sigma.value == 8e5
    assert gm_earth.basis == "standard" and "TCG" in gm_earth.label
    from engine.tier0_kinematics_scalar.records import tt_compatible

    tt = tt_compatible(gm_earth)  # a geocentric scene reads the TT-compatible figure (item 107)
    assert tier5_units.EARTH_GM.value == tt.value.value
    assert tier5_units.EARTH_GM.radius >= 3 * tt.sigma.value
    # the radius is three sigmas plus the scaled sigma's rounding and one outward step of the value
    assert tier5_units.EARTH_GM.radius <= 3 * tt.sigma.value + 2 * math.ulp(tt.value.value)
    j2 = table["J2 of the Earth, zero tide"]
    assert j2.value.value == 1.0826359e-3 and j2.sigma.value == 1e-10
    assert tier5_units.EARTH_J2.value == j2.value.value
    radius = table["equatorial radius of the Earth, zero tide"]
    assert radius.value.value == 6378136.6 and radius.sigma.value == 0.1
    assert tier5_units.EARTH_EQUATORIAL_RADIUS.value == radius.value.value
    assert table["GM of the Sun, TCB-compatible"].sigma.value == 1e10
    assert table["astronomical unit, TDB-compatible"].sigma.value == 3.0
    assert records.IERS_2010_DEFINED["L_G"].value == 6.969290134e-10  # defining, exact in TCG
    assert "IERS" in gm_earth.source.citation and "Table 1.1" in gm_earth.source.where


def test_the_tt_compatible_geocentric_gm_is_the_exact_product_and_the_printed_value():
    from fractions import Fraction

    from engine.tier0_kinematics_scalar.records import tt_compatible

    tcg = records.IERS_2010_TABLE_1_1["GM of the Earth, TCG-compatible"]
    tt = tt_compatible(tcg)
    exact = Fraction("3.986004418e14") * (1 - Fraction("6.969290134e-10"))  # GM_TCG (1 - L_G)
    assert abs(tt.value.value - float(exact)) <= 2 * math.ulp(float(exact))  # the exact product
    assert abs(tt.value.value - 3.986004415e14) <= 5e4  # Table 1.1's printed 3.986004415e14, to 10 digits
    assert "TT" in tt.label and tt.sigma.value == pytest.approx(8e5 * (1 - 6.969290134e-10), rel=1e-12)
    assert tt.range.radius >= 3 * tt.sigma.value  # the range carries three sigmas


def test_the_si_defining_constants_are_exact():
    assert records.CODATA_2022_DEFINED["speed of light"].value == 299792458.0
    assert records.CODATA_2022_DEFINED["elementary charge"].value == 1.602176634e-19
    assert records.CODATA_2022_DEFINED["Planck constant"].value == 6.62607015e-34
    assert units.SPEED_OF_LIGHT.value == 299792458.0
    assert units.ELEMENTARY_CHARGE.value == 1.602176634e-19


def test_codata_2018s_magnetic_constant_stays_as_a_historical_record():
    old = records.CODATA_2018_MU0
    assert old.value.value == 1.25663706212e-6 and old.sigma.value == 1.9e-16
    assert old.value.value != records.CODATA_2022["magnetic constant"].value.value


def test_the_electron_anomaly_is_one_record_fan_2023():
    a_e = records.G_FACTOR_ANOMALY
    assert a_e.value.value == 0.00115965218059 and a_e.sigma.value == 1.3e-13
    assert "Fan" in a_e.source.citation and "071801" in a_e.source.citation
    assert a_e.basis == "standard"

