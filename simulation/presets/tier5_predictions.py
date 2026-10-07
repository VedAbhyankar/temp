"""Tier 5's presets of Newton's predictions, made and tested: Halley's comet's return,
Mercury's perihelion, and Cavendish weighing the Earth.

Each scene is a window a World steps in the sandbox, built from JPL's Horizons; the decades
behind each prediction are the long runs of simulation/predictions.py, precomputed with their
seeds (decision 6), and the preset's evidence sets them beside what the sky did.
"""

from engine.tier0_kinematics_scalar.quantity import (
    DIMENSIONLESS,
    METRE,
    METRE_PER_SECOND,
    SECOND,
    Dimension,
    Quantity,
    decimal,
)
from engine.tier1_vectors.angles import PI
from engine.tier1_vectors.vector import Vector2
from engine.tier2_dynamics.units import KILOGRAM
from engine.tier5_gravitation.units import EARTH_GM, G
from simulation import predictions
from simulation.datasets import cavendish, horizons
from simulation.datasets.predictions import MARCH_1759, MERCURY, PREDICTIONS
from simulation.presets.preset import Preset

DAY = decimal("86400", SECOND)
WATER = decimal("1000", Dimension(mass=1, length=-3))  # kg/m^3: water, the unit of 1798


def mass_of(name):
    """A body's mass for the World, G M over G's middle: the product G M stays as measured,
    and G's range rides in the World's ranges (A5.26)."""
    return horizons.gm(name) / Quantity(G.value, G.dimension)


def halleys_comet_returns(scene):
    scene.set_axes(3)
    scene.set_step_size(decimal("21600", SECOND))  # a quarter of a day
    scene.set_integrator("velocity verlet")
    scene.set_gravitation(True)
    epoch = predictions.HALLEY_EPOCH  # 1682 Aug 31.0 TDB
    for name in ("Sun", "Jupiter", "Saturn"):
        x, v = horizons.state(f"b{horizons.HORIZONS_ID[name]}_1682.txt", epoch)
        scene.add_body(name, x=x, v=v, mass=mass_of(name))
    x, v = horizons.state("halley_1682.txt", epoch)
    scene.add_body("Halley's comet", x=x, v=v, mass=decimal("1000", KILOGRAM))
    scene.stop_at_time(decimal("3456000", SECOND))  # 40 days


def halley_evidence(scene):
    """Each long run's perihelion of 1759 beside the observed one, as the time after 1759
    March 1.0 TDB; the range is the run's truncation, estimated (A5.29)."""
    observed = PREDICTIONS["Halley's comet's perihelion of 1759, after 1759 March 1.0 TDB"]
    runs = predictions.precomputed("halley")["runs"]
    rows = []
    for label, run in runs.items():
        after = (run["return_jd"] - float(MARCH_1759)) * horizons.DAY
        spread = run["truncation_days"] * horizons.DAY
        rows.append((f"Newton's law, {label}", Quantity(after, SECOND, radius=spread), observed))
    return rows


def cavendish_weighs_the_earth(scene):
    scene.set_axes(2)
    scene.set_step_size(decimal("1", SECOND))
    scene.set_integrator("velocity verlet")
    scene.set_gravitation(True)
    scene.add_body(
        "Leaden weight",
        x=Vector2(cavendish.DISTANCE, 0.0 * METRE),
        v=Vector2(0.0 * METRE_PER_SECOND, 0.0 * METRE_PER_SECOND),
        mass=cavendish.WEIGHT,
    )
    scene.add_body(
        "Ball",
        x=Vector2(0.0 * METRE, 0.0 * METRE),
        v=Vector2(0.0 * METRE_PER_SECOND, 0.0 * METRE_PER_SECOND),
        mass=decimal("1", KILOGRAM),
    )
    scene.stop_at_time(decimal("120", SECOND))


def mean_density():
    """The Earth's mean density by Newton's law from today's figures, water 1:
    rho = 3 G M / (4 pi G a^2 b), the GRS80 ellipsoid's volume (A5.2)."""
    volume = 4.0 / 3.0 * PI * cavendish.EQUATOR * cavendish.EQUATOR * cavendish.POLE
    return EARTH_GM / G / volume / WATER


def cavendish_evidence(scene):
    """The modern Earth's mean density beside Cavendish's means."""
    rho = mean_density()
    theory = "Newton's law with today's G M, G and ellipsoid"
    return [(theory, rho, m) for m in cavendish.CAVENDISH.measurements.values()]


def mercurys_perihelion(scene):
    scene.set_axes(3)
    scene.set_step_size(decimal("43200", SECOND))  # half a day
    scene.set_integrator("velocity verlet")
    scene.set_gravitation(True)
    for name in ("Sun", "Venus", "Jupiter", "Mercury"):
        x, v = horizons.state(f"b{horizons.HORIZONS_ID[name]}_1850.txt", "2396758.500000000")
        scene.add_body(name, x=x, v=v, mass=mass_of(name))  # 1850 Jan 1.0 TDB
    scene.stop_at_time(decimal("7603200", SECOND))  # 88 days, one turn of Mercury


def mercury_evidence(scene):
    """Newton's law, the general precession and the planets' pull, beside the observed advance:
    the planets' share from the long runs at h/2, its range their truncation, estimated
    (A5.29), and Clemence's precession at three standard uncertainties (A0.40)."""
    rates = predictions.precomputed("mercury")["rates_arcsec_per_century"]
    alone, every = rates["the Sun alone"], rates["every planet"]
    coarse, fine = every[0] - alone[0], every[1] - alone[1]
    planets = Quantity(fine, DIMENSIONLESS, radius=abs(coarse - fine) / 3)
    precession = MERCURY[
        "The general precession of the equinoxes in Mercury's longitude, arcseconds a century"
    ]
    newton = planets + precession.range
    observed = MERCURY["Mercury's perihelion's observed advance, arcseconds a century"]
    return [("Newton's law: the general precession and every planet's pull", newton, observed)]


PREDICTION_PRESETS = [
    Preset(
        "HALLEYS_COMET_RETURNS",
        "Halley's comet returns",
        "The comet of 1682 run forward to 1759 from its fitted orbit: under the Sun alone it "
        "comes back in 1760 February; with Jupiter and Saturn, 1759 March 23.6; with every "
        "planet, March 10.4, beside the March 13.06 observed.",
        halleys_comet_returns,
        focus="Halley's comet",
        view="solid",
        strobe=None,
        tier=5,
        evidence=halley_evidence,
    ),
    Preset(
        "CAVENDISH_WEIGHS_THE_EARTH",
        "Cavendish weighs the Earth",
        "A 1 kg ball 8.85 inches from Cavendish's 158 kg leaden weight is drawn toward it at "
        "2.09e-7 m/s^2; set beside the Earth's pull that weighs the Earth: 5.513 times water "
        "today, against the 5.48 Cavendish found in 1798.",
        cavendish_weighs_the_earth,
        focus="Ball",
        view="plane",
        strobe=None,
        tier=5,
        evidence=cavendish_evidence,
    ),
    Preset(
        "MERCURYS_PERIHELION",
        "Mercury's perihelion, the first hint",
        "The planets turn Mercury's perihelion 530.1 arcseconds a century in Newton's law, "
        "Clemence 531.5; with the equinox's 5025.6 that leaves 44 of the observed 5599.7 "
        "unexplained, beyond a hundred standard uncertainties: the trigger to Tier 15b.",
        mercurys_perihelion,
        focus="Mercury",
        view="solid",
        strobe=None,
        tier=5,
        evidence=mercury_evidence,
    ),
]
