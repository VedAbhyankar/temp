"""Tier 5's presets: scenes for every kind of question gravitation between
bodies and the three integrators answer. A ball falls in Earth's field under
velocity Verlet and under symplectic Euler, its calculator checking every step.
Bodies pull one another by Newton's law: a satellite circles the Earth under
each integrator, Mercury runs its ellipse, probes leave the Earth or fall back,
two stars circle their centre, the Earth and the Moon drift together, three
bodies chase one another round a figure eight, a probe falls from the Moon's
distance, two lead balls pull together as they fall, and a satellite's engine
raises its orbit. Under gravitation there is no calculator: the readings are
the system's momentum and energy, and the ranges are the World's estimates.
Each build function calls the Scene's public methods and nothing else, written
out in full so its explainer can show the very same code.
"""

from mathematics.quantity import (
    DIMENSIONLESS,
    METRE,
    SECOND,
    Quantity,
    decimal,
)
from mathematics.angles import PI
from physics.gravitation.units import EARTH_GM, EARTH_RADIUS, G
from simulation.datasets.density import DENSITY, WATER
from simulation.datasets.moon_test import NEWTON_MOON, newton_distance
from simulation.datasets.planets import ORBITS
from simulation.presets.evidence import named
from simulation.presets.programs import from_programs
from simulation.presets.saved_runs import SAVED_RUNS, SavedRun


# The three orbits' full runs, 73 s, three turns of the Euclidean circle, take eight to thirteen
# minutes with the World's estimate at every step: saved, played from their files (decision 6),
# their readings kept every 0.1 s and at the moments the explainers, the notes and the book quote.
ORBIT_RUN = SavedRun(
    "73",
    moments=("0.005", "2", "6.6", "12.16", "14", "14.5", "16", "24.32", "33", "48.64", "50", "66"),
)
SAVED_RUNS["orbit"] = ORBIT_RUN  # the programs' `saved "orbit"`


# --- evidence: what was measured (simulation.data, A0.40) ---------------------------------


def period_power(exponent):
    """The power of the radius a circular orbit's period goes as, under a pull as 1/r^n:
    v^2 / r = k / r^n gives T = 2 pi r / v as r^((n + 1) / 2)."""
    return (decimal(exponent, DIMENSIONLESS) + 1.0) / 2.0


def _kepler_evidence(scene):
    """Newton's inverse square, and a pull as the inverse cube, beside the planets."""
    power = ORBITS["The planets' periods, the power of the semimajor axis"]
    return [
        ("Newton, a pull as 1/r^2: T as a^(3/2)", period_power("2"), power),
        ("A pull as 1/r^3: T as a^2", period_power("3"), power),
    ]


def earth_density():
    """The Earth's mean density over water's, 3 G M / (4 pi G R^3) / rho_water, from the
    measured G M and G the engine holds (A5.2) and its mean radius."""
    volume = 4.0 * PI * EARTH_RADIUS * EARTH_RADIUS * EARTH_RADIUS / 3.0
    return EARTH_GM / G / volume / WATER


def _cavendish_evidence(scene):
    """Newton's law with today's G, beside Cavendish's torsion balance and Maskelyne's hill."""
    theory = "Newton's law, CODATA's G and the Earth's G M"
    return [
        (theory, earth_density(), DENSITY["Cavendish, the Earth's density over water's"]),
        (theory, earth_density(), DENSITY["Maskelyne's Schehallien, as Cavendish reports it"]),
    ]


MINUTE = decimal("60", SECOND)


def moon_fall_in_a_minute(scene, distance=None):
    """How far a probe falls from rest in a minute at a distance: the pull G M / r0^2 of the
    scene's Earth body acting for 60 s, half a t^2 of it. At the scene's own distance (the probe's
    gap to the Earth, when `distance` is None) the pull grows as the probe falls, so the fall is at
    least half a0 t^2 and at most that with the pull at r0 - s, below it by 3 s / r0 of itself
    (s / r0 under a tenth), the range between. At another distance (Newton's, 60 Picard radii) the
    same law gives the same fall, with the same range."""
    earth = named(scene, "Earth")
    if distance is None:
        probe = named(scene, "Probe")
        trace_earth, trace_probe = scene.trace(earth.id), scene.trace(probe.id)
        distance = Quantity(
            trace_probe.column("x", 0)[0] - trace_earth.column("x", 0)[0],
            METRE,
            radius=trace_probe.radii("x", 0)[0] + trace_earth.radii("x", 0)[0],
        )
    pull = G * earth.mass / distance / distance
    least = pull * MINUTE * MINUTE / decimal("2", DIMENSIONLESS)
    return least.widened_by(Quantity(3.0 * least.value * least.value / distance.value, METRE))


def _moon_test_evidence(scene):
    """Newton's law at Newton's distance, beside the fall he printed at it. The scene's probe sits
    at 384 400 km, where Newton's law gives a fall 1 per cent less: the comparison is made at his
    60 Picard radii, the distance his figure and its sigma belong to (data.md, a like comparison)."""
    theory = "Newton's law, the Earth's pull at 60 of Picard's radii, acting for 60 s"
    return [
        (
            theory,
            moon_fall_in_a_minute(scene, newton_distance()),
            NEWTON_MOON["Newton's moon test, the Moon's fall in one minute"],
        )
    ]


TIER5_PRESETS = from_programs(
    5,
    (
        "VERLET_ENERGY_KEPT",
        "SYMPLECTIC_FALL",
        "SATELLITE_VERLET",
        "ORBIT_IN_COMPONENTS",
        "SATELLITE_SYMPLECTIC",
        "SATELLITE_EULER",
        "MERCURY_ELLIPSE",
        "ESCAPE_SPEED",
        "BINARY_STARS",
        "EARTH_AND_MOON",
        "FIGURE_EIGHT",
        "FALL_FROM_THE_MOONS_DISTANCE",
        "BALLS_PULL_AS_THEY_FALL",
        "ORBIT_RAISING_BURN",
        "EUCLIDEAN_ORBIT",
        "TAXICAB_ORBIT_BY_POTENTIAL",
        "TAXICAB_ORBIT_BY_FORCE",
        "FIELD_WITH_MEMBERS",
        "FIELD_TURNED_OFF",
    ),
)
