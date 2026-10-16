"""The Galilean moons' G M from JPL's satellite physical parameters (JUP365), read in tier5_newton (P10).

The figures are the page https://ssd.jpl.nasa.gov/sats/phys_par/ prints, in km^3/s^2, with the sigma it
gives. Each record holds the figure in m^3/s^2 (x 1e9) and its standard uncertainty.
"""

from engine.tier0_kinematics_scalar import records
from engine.tier5_gravitation import units


def test_the_galilean_moons_gm_are_jup365_as_printed_with_their_sigmas():
    moons = records.JUP365_GALILEAN_GM
    assert moons["Io"].value.value == 5.95991547e12 and moons["Io"].sigma.value == 1.35e6
    assert moons["Europa"].value.value == 3.2027121e12 and moons["Europa"].sigma.value == 1.81e6
    assert moons["Ganymede"].value.value == 9.88783275e12 and moons["Ganymede"].sigma.value == 2.47e6
    assert moons["Callisto"].value.value == 7.1792834e12 and moons["Callisto"].sigma.value == 3.24e6
    assert "JUP365" in moons["Io"].source.citation
    assert "phys_par" in moons["Io"].source.url


def test_the_newton_moons_are_given_by_their_gm_from_the_record():
    assert units.IO_GM.value == records.JUP365_GALILEAN_GM["Io"].value.value
    assert units.CALLISTO_GM.value == records.JUP365_GALILEAN_GM["Callisto"].value.value
