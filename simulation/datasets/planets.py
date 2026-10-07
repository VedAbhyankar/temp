"""The planets' orbits, measured: Kepler's third law tried on eight planets.

NASA's planetary fact sheets give each planet's semimajor axis and sidereal period, printed
without an uncertainty. The figure tested is the power b of T = c a^b fitted to the eight in
logarithms, its sigma estimated from the scatter about that power law with a free power
(A0.40, DATA.md, rule 3), so it tests any one power. The sheets' "Orbital Period" on the
comparison page is the tropical period, the year from equinox to equinox; the sidereal
period, measured against the stars, is the one Kepler's law speaks of, and is used here.
Figures are copied as printed, in the printed units, and converted in code.
"""

from engine.tier0_kinematics_scalar.quantity import DIMENSIONLESS
from simulation.data import Dataset, Source, stated
from simulation.datasets.galileo import power_law

PLANETS = (
    ("Mercury", "57.909", "87.969"),
    ("Venus", "108.210", "224.701"),
    ("Earth", "149.598", "365.256"),
    ("Mars", "227.956", "686.980"),
    ("Jupiter", "778.479", "4332.589"),
    ("Saturn", "1432.041", "10755.699"),
    ("Uranus", "2867.043", "30685.400"),
    ("Neptune", "4514.953", "60189.018"),
)


def fact_sheet(planet):
    """The NASA fact sheet of one planet."""
    return Source(
        f"D. R. Williams, '{planet} Fact Sheet', NASA Goddard Space Flight Center, National "
        "Space Science Data Coordinated Archive (retrieved 2026-10-06)",
        where="'Orbital parameters': 'Semimajor axis (10^6 km)' and 'Sidereal orbit period "
        "(days)', " + ", ".join(f"{a} and {t}" for name, a, t in PLANETS if name == planet),
        url=f"https://nssdc.gsfc.nasa.gov/planetary/factsheet/{planet.lower()}fact.html",
    )


SHEETS = {name: fact_sheet(name) for name, _, _ in PLANETS}

ORBITS = Dataset(
    "ORBITS",
    "The eight planets' semimajor axes and sidereal periods, and Kepler's third law",
    SHEETS["Mercury"],
    [
        power_law(
            "The planets' periods, the power of the semimajor axis",
            [a for _, a, _ in PLANETS],
            [t for _, _, t in PLANETS],
            SHEETS["Mercury"],
            "T = c a^b fitted to the eight planets in logarithms; each planet's figures from "
            "its own fact sheet.",
        )
    ]
    + [
        stated(f"{name}'s semimajor axis, 10^6 km", a, DIMENSIONLESS, SHEETS[name])
        for name, a, _ in PLANETS
    ]
    + [
        stated(f"{name}'s sidereal period, days", t, DIMENSIONLESS, SHEETS[name])
        for name, _, t in PLANETS
    ],
    note="No uncertainty is printed. The power's sigma comes from the scatter of eight "
    "planets about a power law with a free power, six degrees of freedom; it holds the "
    "planets' own masses (Jupiter's shortens its period by 5 parts in 10^4) and the "
    "sheets' rounding. The sheets print thousands with a comma (4,332.589), dropped here.",
)
