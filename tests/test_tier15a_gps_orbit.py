"""Tier 15a's GPS preset is a real orbit: the satellite clock is bound to the Earth (audit D7).

The satellite is a body with mass, pulled by the planet's G M from the record, started at GPS's semi-major axis with
the circular speed along its tangent. Its distance from the Earth's centre must stay within the orbit's range over a
day, and the day's offset must be Ashby's +38.6 μs, whose source is simulation/datasets/relativity.py.
"""

import math

import pytest

from engine.tier5_gravitation.units import EARTH_GM, EARTH_RADIUS
from simulation import presets
from simulation.datasets.relativity import RELATIVITY
from simulation.presets.evidence import named

R = EARTH_RADIUS.value  # the origin is the surface: the centre lies R below it
ORBIT = RELATIVITY["GPS orbit's semi-major axis"].value.value  # m, Ashby (2003), section 9
OFFSET = RELATIVITY["GPS clock's fractional rate offset"].value.value  # Ashby, equation 35: frequency, dimensionless
DAY_S = 86400.0


@pytest.fixture(scope="module")
def gps():
    scene = presets.load(presets.find_preset("GPS_CLOCKS"))
    assert scene.run()
    return scene


def test_the_satellite_stays_on_gps_s_orbit_over_a_day(gps):
    satellite = named(gps, "Satellite clock")
    x = gps.trace(satellite.id).column("x", 0)
    y = gps.trace(satellite.id).column("x", 1)
    radii = [(a * a + (b + R) * (b + R)) ** 0.5 for a, b in zip(x, y)]  # from the centre
    assert abs(radii[0] - ORBIT) < 1.0  # starts on the orbit (1 m)
    assert max(abs(r - ORBIT) for r in radii) < 0.001 * ORBIT  # bound to the Earth: within 0.1 % of a
    assert max(radii) < 2 * ORBIT  # not the 361 261 km straight line of the old preset (audit D7)


def test_the_satellite_covers_its_orbit_about_twice_in_a_day(gps):
    satellite = named(gps, "Satellite clock")
    x = gps.trace(satellite.id).column("x", 0)
    y = [b + R for b in gps.trace(satellite.id).column("x", 1)]  # about the centre
    angle = 0.0
    for k in range(1, len(x)):
        step = math.atan2(x[k - 1] * y[k] - y[k - 1] * x[k], x[k - 1] * x[k] + y[k - 1] * y[k])
        angle += step
    turns = abs(angle) / (2 * math.pi)  # clockwise from the tangent: the sign is the direction
    assert abs(turns - DAY_S / (2 * math.pi * math.sqrt(ORBIT ** 3 / EARTH_GM.value))) < 0.01


def test_the_day_s_offset_is_ashby_s_38_6_microseconds_within_its_range(gps):
    evidence = {theory: (prediction, measurement)
                for theory, prediction, measurement in presets.find_preset("GPS_CLOCKS").evidence(gps)}
    net, _ = evidence["Tier 15a, the height and the speed, from the path integrals"]
    micro = -net.value * DAY_S * 1e6  # the orbit's path integral, a day's gain, in microseconds
    published = -OFFSET * DAY_S * 1e6  # Ashby's offset from the record: 38.58 microseconds
    assert abs(published - 38.6) < 0.05
    assert abs(micro - published) < 0.05  # the orbit's gain agrees with the record to 50 ns a day
