"""Tier 5's presets of Newton's predictions, made and tested: Halley's comet's return, Uranus's
wandering and Neptune found, Mercury's perihelion, and Cavendish weighing the Earth.

Each scene is a window a World steps in the sandbox, built from JPL's Horizons; the decades
behind each prediction are the long runs of simulation/predictions.py, precomputed with their
seeds (decision 6), and the preset's evidence sets them beside what the sky did.
"""

import math

from engine.tier0_kinematics_scalar.quantity import (
    DIMENSIONLESS,
    METRE,
    METRE_PER_SECOND,
    SECOND,
    Dimension,
    Quantity,
    decimal,
    sqrt,
)
from engine.tier1_vectors.angles import PI
from engine.tier1_vectors.vector import Vector2
from engine.tier2_dynamics.units import KILOGRAM
from engine.tier5_gravitation.units import EARTH_GM, G
from simulation import predictions
from simulation.data import ROOT_THREE, Measurement
from simulation.datasets import cavendish, horizons
from simulation.datasets.predictions import MARCH_1759, MERCURY, PREDICTIONS
from simulation.presets.preset import Preset
from simulation.scene import Scene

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
    when = predictions.HALLEY_TP_JD  # Halley's perihelion, 1682 Sept. 14, 19 h 39 m Gregorian
    for name in ("Sun", "Jupiter", "Saturn"):
        x, v = horizons.state(f"b{horizons.HORIZONS_ID[name]}_halley1705.txt", when)
        scene.add_body(name, x=x, v=v, mass=mass_of(name))
    x, v = predictions.halley_1705_state()  # on Halley's own elements of 1705
    scene.add_body("Halley's comet", x=x, v=v, mass=decimal("1000", KILOGRAM))
    scene.stop_at_time(decimal("3456000", SECOND))  # 40 days


def beside(observed, sigma, note):
    """The observed perihelion as the reference for a prediction whose own standard uncertainty
    is `sigma` (a Quantity in s): the two in quadrature, sqrt(sigma_obs^2 + sigma^2), the
    standard uncertainty of their difference (JCGM 100:2008, 5.1.2; A0.40). With sigma None
    the prediction's uncertainty is unknown, and so is the difference's: a statement, and the
    comparison is undecided (A0.40)."""
    if sigma is None:  # A0.40: an unknown uncertainty on either side decides nothing
        return Measurement(observed.label, observed.value, None, observed.source, note, "unknown")
    both = sqrt(observed.sigma * observed.sigma + sigma * sigma)
    return Measurement(observed.label, observed.value, both, observed.source, note, "stated")


def halley_evidence(scene):
    """Clairaut's announcement and each long run's perihelion of 1759 beside the observed one,
    as the time after 1759 March 1.0 TDB. Clairaut's month enters in quadrature with the
    observed sigma, read as a standard uncertainty and as a maximum (A0.40). Each run's range is
    its truncation, an estimate (A5.29): the runs from Halley's own orbit of 1705 with his mean
    period, the planets' pull counted twice; that orbit as Clairaut made it, its period chosen
    to meet 1607 (A5.31); the orbit fitted later to 1682-1836 (SAO/1682), labelled hindsight.
    Halley printed no uncertainty for his elements: the runs as Clairaut made them with planets
    take the trace's sigma, his errors of 1607 carried onto his 1682 elements (halley_trace,
    an estimate, worked for Jupiter and Saturn and applied to each planet set). The Sun alone
    returns 27 352.16 days on whatever the angles, the 76-year runs count the pulls twice, and
    SAO/1682 prints no uncertainty: those comparisons are undecided (A0.40)."""
    observed = PREDICTIONS["Halley's comet's perihelion of 1759, after 1759 March 1.0 TDB"]
    clairaut = PREDICTIONS[
        "Clairaut's perihelion of 1759, announced November 1758, after 1759 March 1.0"
    ]
    rows = []
    for reading, sigma in (("standard", clairaut.sigma), ("maximum", clairaut.sigma / ROOT_THREE)):
        note = f"Clairaut's month read as a {reading} uncertainty, in quadrature with the observed"
        theory = f"Clairaut's announcement, November 1758: his month as a {reading}"
        rows.append((theory, clairaut.value, beside(observed, sigma, note)))
    unknown = beside(observed, None, "no uncertainty printed for the orbit the run starts from")
    trace = predictions.precomputed("halley_trace")
    elements = beside(
        observed,
        Quantity(trace["sigma_days"] * horizons.DAY, SECOND),
        "the prediction's sigma from Halley's errors of 1607 (halley_trace), an estimate, in "
        "quadrature with the observed",
    )
    for name, orbit in (("halley_1705", "Halley's 1705 orbit, his 76 years: pulls counted twice"),
                        ("halley_clairaut", "Halley's orbit as Clairaut made it, through 1607"),
                        ("halley", "the orbit fitted to 1682-1836, hindsight")):  # fmt: skip
        for label, run in predictions.precomputed(name)["runs"].items():
            after = (run["return_jd"] - float(MARCH_1759)) * horizons.DAY
            spread = run["truncation_days"] * horizons.DAY
            theory = f"Newton's law, {orbit}, {label} (range estimated)"
            known = name == "halley_clairaut" and label != "the Sun alone"
            rows.append(
                (theory, Quantity(after, SECOND, radius=spread), elements if known else unknown)
            )
    return rows


def uranus_and_neptune(scene):
    scene.set_axes(3)
    scene.set_step_size(decimal("432000", SECOND))  # five days
    scene.set_integrator("velocity verlet")
    scene.set_gravitation(True)
    for name in ("Sun", "Jupiter", "Saturn", "Uranus", "Neptune"):
        x, v = horizons.state(f"b{horizons.HORIZONS_ID[name]}_1781_1847.txt", "2386157.500000000")
        scene.add_body(name, x=x, v=v, mass=mass_of(name))  # 1820 Dec 23.0 TDB
    scene.stop_at_time(decimal("63072000", SECOND))  # 730 days


def neptune_evidence(scene):
    """Each run's place for the unseen planet on 1847 Jan 1.0, and Le Verrier's, beside Galle's
    planet carried to that day; DE441's Neptune beside Galle's place of 23 September. Every
    longitude from the mean equinox of the date, in degrees; the range is the run's truncation,
    estimated (A5.29)."""
    run = predictions.precomputed("uranus")
    shift = run["precession_1847_deg"]
    carried = PREDICTIONS[
        "Galle's planet carried to 1 January 1847, heliocentric longitude, in degrees"
    ]
    rows = []
    for radius, fit in run["unseen_planet"].items():
        coarse, fine = fit["h"]["longitude_j2000_deg"], fit["half"]["longitude_j2000_deg"]
        spread = max(abs(coarse - fine) / 3, 1e-9)
        place = Quantity(fine + shift, DIMENSIONLESS, radius=spread)
        rows.append(
            (
                f"Newton's law, an unseen planet on a circle of {radius} AU (range estimated)",
                place,
                carried,
            )
        )
    le_verrier = PREDICTIONS[
        "Le Verrier's true heliocentric longitude of the planet, 1 January 1847, in degrees"
    ]
    rows.append(("Le Verrier's elements (31 August 1846)", le_verrier.value, carried))
    _, _, of_date = predictions.neptune_longitude("1847")
    rows.append(("DE441's Neptune, 1 January 1847", decimal(repr(of_date), DIMENSIONLESS), carried))
    galle = PREDICTIONS["Galle's planet, heliocentric longitude 23 September 1846, in degrees"]
    _, _, of_date = predictions.neptune_longitude("galle")
    rows.append(("DE441's Neptune at Galle's moment", decimal(repr(of_date), DIMENSIONLESS), galle))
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
    """The planets' pull on Mercury's perihelion beside what the observations leave once the
    equinox's motion is taken out: the observed advance less the general precession, two
    measurements whose standard uncertainties combine in quadrature, sqrt(0.41^2 + 0.50^2)
    = 0.65 (JCGM 100:2008, 5.1.2; A0.40). The planets' share is the long runs' at h/2, its
    range their truncation, an estimate (A5.29)."""
    rates = predictions.precomputed("mercury")["rates_arcsec_per_century"]
    alone, every = rates["the Sun alone"], rates["every planet"]
    coarse, fine = every[0] - alone[0], every[1] - alone[1]
    planets = Quantity(fine, DIMENSIONLESS, radius=abs(coarse - fine) / 3)  # A5.29: estimate
    observed = MERCURY["Mercury's perihelion's observed advance, arcseconds a century"]
    precession = MERCURY[
        "The general precession of the equinoxes in Mercury's longitude, arcseconds a century"
    ]
    left = Measurement(
        "Mercury's observed advance less the general precession, arcseconds a century",
        observed.value - precession.value,
        sqrt(observed.sigma * observed.sigma + precession.sigma * precession.sigma),
        observed.source,
        "5599.74 +- 0.41 less 5025.645 +- 0.50, the two sigmas in quadrature",
        "stated",
    )
    theory = "Newton's law: every planet's pull, the long runs (range estimated)"
    return [(theory, planets, left)]


PREDICTION_PRESETS = [
    Preset(
        "HALLEYS_COMET_RETURNS",
        "Halley's comet returns",
        "Halley's own orbit of 1682 (Synopsis, 1705) run to 1759: under the Sun alone it "
        "returns 1758 Sep 16.3, his 76 years; with the planets 1757 Sep 15.8, their pull counted "
        "twice; shot to his 1607 perihelion as Clairaut worked, 1758 Dec 23.5; the orbit fitted "
        "later returns Mar 10.4, beside the Mar 13.06 observed and Clairaut's mid-April.",
        halleys_comet_returns,
        focus="Halley's comet",
        view="solid",
        strobe=None,
        tier=5,
        evidence=halley_evidence,
    ),
    Preset(
        "UNSEEN_PLANET_FOUND",
        "Uranus wanders and Neptune is found",
        "Uranus fitted to its places to 1820 strays 158 arcseconds by 1845; an unseen planet on a "
        "circle, fitted to the strays, lies 1.2 degrees from where Galle found Neptune for a "
        "circle of 30 AU and 12.5 degrees for Le Verrier's 36.154 AU.",
        uranus_and_neptune,
        focus="Uranus",
        view="solid",
        strobe=None,
        tier=5,
        evidence=neptune_evidence,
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
        "unexplained, 68 standard uncertainties out: the trigger to Tier 15b.",
        mercurys_perihelion,
        focus="Mercury",
        view="solid",
        strobe=None,
        tier=5,
        evidence=mercury_evidence,
    ),
]


def long_run_beside_the_world():
    """A5.29's check: the Mercury window stepped by a World (the preset's scene) and by a
    LongRun from the same states at the same step, Mercury's places compared at the end.
    Returns (distance between the two runs' Mercury in m, the World's declared range on
    Mercury's place, the largest of its axes, in m, whether the float run lies inside)."""
    scene = Scene()
    mercurys_perihelion(scene)
    scene.run()
    names = [obj.name for obj in scene.objects()]
    run = predictions.mercury_start([n for n in names if n not in ("Sun", "Mercury")])
    run.run(43200.0, 7603200.0)
    world = scene.reading(next(o for o in scene.objects() if o.name == "Mercury").id).x
    floats = run.x[run.index("Mercury")]
    apart = math.sqrt(sum((w.value - f) ** 2 for w, f in zip(world, floats)))
    inside = all(w.lower <= f <= w.upper for w, f in zip(world, floats))  # A5.29: the check
    return apart, max(w.radius for w in world), inside
