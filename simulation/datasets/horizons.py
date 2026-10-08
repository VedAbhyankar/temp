"""The Sun, the planets and Halley's comet as JPL's Horizons gives them: states and masses.

Each file under files/horizons/ is the whole text the Horizons API returned, kept as it came
(retrieved 2026-10-07; files/horizons/README.md gives every query). A state is a row of the
vector table: JD (TDB), the calendar date, x, y, z in km and vx, vy, vz in km/s, relative to
the Solar System barycentre (centre 500@0) in the ecliptic and mean equinox of J2000. The
planets' states are those of DE441, whose fit to the observations from 1550 to 2650 is
the best reconstruction of where the planets were (Park et al. 2021); Halley's comet's are
the integration of the orbit fitted to the 1682 observations ("SAO/1682", record 90000026).

The mass parameters G M are Park et al.'s Table 2, the values DE440 and DE441 were built
with, in km^3/s^2 as printed. A planet's is its system's, moons and all, since the planets
are followed by the barycentres of their systems (3 for the Earth and the Moon, 4 to 8).

These states serve as the start of a run and as the sky a run is set beside. Their
uncertainties are far below the effects compared here (a planet's place in the 1700s to
arcseconds, against residuals of arcminutes); Horizons prints none for these records, so
each comparison with them names the figure as a statement (A0.40, DATA.md).
"""

from pathlib import Path

from engine.tier0_kinematics_scalar.quantity import DIMENSIONLESS, METRE, METRE_PER_SECOND, decimal
from engine.tier1_vectors.vector import Vector
from engine.tier5_gravitation.long_run import GM
from simulation.data import Source

FILES = Path(__file__).resolve().parent / "files" / "horizons"
THOUSAND = decimal("1000", DIMENSIONLESS)  # metres in a kilometre, exact
KM3_S2 = decimal("1e9", DIMENSIONLESS)  # m^3 in a km^3, exact
DAY = 86400.0  # s, the Julian day of the ephemerides, exact

HORIZONS = Source(
    "JPL Solar System Dynamics, Horizons system, API version 1.2, vector tables (DE441; "
    "small-body records of 1P/Halley)",
    "files/horizons/*.txt, retrieved 2026-10-07",
    "https://ssd.jpl.nasa.gov/api/horizons.api",
)
PARK = Source(
    "R. S. Park, W. M. Folkner, J. G. Williams and D. H. Boggs, 'The JPL Planetary and Lunar "
    "Ephemerides DE440 and DE441', The Astronomical Journal 161, 105 (2021)",
    "Table 2, 'Planetary Masses Used in DE440 and DE441', p. 4",
    "https://ssd.jpl.nasa.gov/doc/Park.2021.AJ.DE440.pdf",
)

# Park et al. (2021), Table 2, in km^3/s^2 as printed. The Earth's line is the Earth-Moon
# barycentre's: GM_Earth 398600.435507 plus GM_Moon 4902.800118.
GM_PRINTED = {
    "Sun": "132712440041.279419",
    "Mercury": "22031.868551",
    "Venus": "324858.592000",
    "Earth and Moon": "403503.235625",
    "Mars": "42828.375816",
    "Jupiter": "126712764.100000",
    "Saturn": "37940584.841800",
    "Uranus": "5794556.400000",
    "Neptune": "6836527.100580",
}
HORIZONS_ID = {
    "Sun": "10",
    "Mercury": "199",
    "Venus": "299",
    "Earth and Moon": "3",
    "Mars": "4",
    "Jupiter": "5",
    "Saturn": "6",
    "Uranus": "7",
    "Neptune": "8",
}
PLANETS = tuple(name for name in GM_PRINTED if name != "Sun")


def gm(name):
    """The body's G M from Park et al.'s Table 2, a quantity in m^3/s^2; a comet's is zero."""
    if name not in GM_PRINTED:
        return decimal("0", GM)
    return decimal(GM_PRINTED[name], GM) * KM3_S2


def rows(filename):
    """Every state in a Horizons vector table: (JD, date, [x, y, z] km, [vx, vy, vz] km/s),
    the numbers as printed, as texts."""
    text = (FILES / filename).read_text(encoding="utf-8")
    body = text.split("$$SOE", 1)[1].split("$$EOE", 1)[0]
    found = []
    for line in body.strip().splitlines():
        cells = [c.strip() for c in line.split(",") if c.strip()]
        found.append((cells[0], cells[1], cells[2:5], cells[5:8]))
    return found


def state(filename, jd):
    """(place, velocity) at the Julian day `jd` (a text as printed), as Vectors in SI."""
    for day, _, x, v in rows(filename):
        if day == jd:
            place = Vector(*(decimal(c, METRE) * THOUSAND for c in x))
            return place, Vector(*(decimal(c, METRE_PER_SECOND) * THOUSAND for c in v))
    raise KeyError(f"{filename} has no state at JD {jd}")
