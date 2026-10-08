"""Tier 5's presets of Neptune predicted and found: Uranus's stray, Le Verrier's planet and
Adams's run as printed, and the inverse problem's family of solutions.

Each scene is a window a World steps in the sandbox, built from JPL's Horizons and the printed
elements; the 157 years behind each prediction are the long runs of simulation/neptune.py and
simulation/predictions.py, precomputed with their seeds (decision 6). Every longitude is
counted from the mean equinox of the date, as Le Verrier and Adams counted them.
"""

from engine.tier0_kinematics_scalar.quantity import (
    DIMENSIONLESS,
    METRE,
    METRE_PER_SECOND,
    SECOND,
    Quantity,
    decimal,
)
from engine.tier1_vectors.vector import Vector3
from engine.tier5_gravitation.units import G
from simulation import neptune, predictions
from simulation.datasets import horizons
from simulation.datasets.predictions import PREDICTIONS
from simulation.presets.preset import Preset

LATE_1846 = "2395620.500000000"  # 1846 Nov 20.0 TDB, DE441's last sample before 1847
GALLE = PREDICTIONS["Galle's planet, heliocentric longitude 23 September 1846, in degrees"]
CARRIED = PREDICTIONS["Galle's planet carried to 1 January 1847, heliocentric longitude, in degrees"]
LAST_DIGIT = 1.0 / 120.0  # degrees: half a minute of arc, the last printed digit of a longitude
# degrees: the family's places at Galle's moment, refitted at h/2 = 2.5 days from their own
# parameters, move by at most 0.0315 degrees. The places shown are the fits at h = 5 days, whose
# error for a method of second order is 4/3 |r_h - r_(h/2)| = 0.042, rounded up (A5.29, an estimate)
FAMILY_STEP = 0.042


def mass_of(name):
    """A body's mass for the World, G M over G's middle (A5.26)."""
    return horizons.gm(name) / Quantity(G.value, G.dimension)


def _planets_late_1846(scene):
    scene.set_axes(3)
    scene.set_step_size(decimal("432000", SECOND))  # five days
    scene.set_integrator("velocity verlet")
    scene.set_gravitation(True)
    for name in ("Sun", "Jupiter", "Saturn", "Uranus", "Neptune"):
        x, v = horizons.state(f"b{horizons.HORIZONS_ID[name]}_1690_1847.txt", LATE_1846)
        scene.add_body(name, x=x, v=v, mass=mass_of(name))


def _add_predicted(scene, author, label):
    """The author's planet on its printed ellipse at 1846 Nov 20.0, about the Sun of DE441."""
    sun_x, sun_v = horizons.state("b10_1690_1847.txt", LATE_1846)
    place, velocity = neptune.predicted_state(author, float(LATE_1846))
    x = sun_x + Vector3(*(decimal(repr(c), METRE) for c in place))
    v = sun_v + Vector3(*(decimal(repr(c), METRE_PER_SECOND) for c in velocity))
    mass = mass_of("Sun") * decimal(repr(neptune.neptune.mass_over_sun(author)), DIMENSIONLESS)
    scene.add_body(label, x=x, v=v, mass=mass)


def le_verriers_planet(scene):
    _planets_late_1846(scene)
    _add_predicted(scene, "Le Verrier", "Le Verrier's planet")
    scene.stop_at_time(decimal("63072000", SECOND))  # 730 days


def adams_planet(scene):
    _planets_late_1846(scene)
    _add_predicted(scene, "Adams, October 1845", "Adams's planet (1845)")
    _add_predicted(scene, "Adams, Hypothesis II (September 1846)", "Adams's planet (1846)")
    scene.stop_at_time(decimal("63072000", SECOND))  # 730 days


def inverse_problem(scene):
    _planets_late_1846(scene)
    scene.stop_at_time(decimal("63072000", SECOND))  # 730 days


def _place(degrees_value, radius):
    return Quantity(degrees_value, DIMENSIONLESS, radius=radius)


def _run_place(run):
    """The run's place on 1847 Jan 1.0 at h/2, its range the truncation estimated (A5.29)."""
    coarse, fine = run["h"]["longitude_1847_of_date_deg"], run["half"]["longitude_1847_of_date_deg"]
    return _place(fine, max(abs(coarse - fine) / 3, 1e-9))


def _prediction_rows(author, label):
    run = neptune.precomputed()["predictions"][author]
    return [
        (f"{label}, on its ellipse at Galle's moment", _place(run["at_galle"][0], LAST_DIGIT), GALLE),
        (f"{label}, run with Uranus from 1690, 1847 Jan 1.0 (range estimated)", _run_place(run), CARRIED),
    ]


def le_verrier_evidence(scene):
    """Le Verrier's planet beside Galle's place: on his ellipse at Galle's moment, its range
    half a minute of arc, the last printed digit; run from 1690 with Uranus to 1847, its range
    the truncation, estimated (A5.29). Galle's place prints no uncertainty: undecided."""
    rows = _prediction_rows("Le Verrier", "Le Verrier's elements")
    printed = PREDICTIONS["Le Verrier's true heliocentric longitude of the planet, 1 January 1847, in degrees"]
    rows.append(("Le Verrier's printed place, 326 deg 32'", printed.value, CARRIED))
    return rows


def adams_evidence(scene):
    """Adams's planets of October 1845 and September 1846 beside Galle's place, and beside the
    place he worked from Challis's sightings of August 1846 (ranges as for Le Verrier's)."""
    rows = _prediction_rows("Adams, October 1845", "Adams's elements of October 1845")
    rows += _prediction_rows("Adams, Hypothesis II (September 1846)", "Adams's Hypothesis II")
    challis = neptune.neptune.NEPTUNE[
        "Adams's heliocentric longitude of the planet, 4 August 1846, from Challis's places, in degrees"
    ]
    august = neptune.longitude_of_date("Adams, October 1845", neptune.julian_day(1846, 8, 4))[0]
    rows.append(("Adams's elements of October 1845, 4 August 1846", _place(august, LAST_DIGIT), challis))
    return rows


def inverse_evidence(scene):
    """The inverse problem's best fit for each fixed axis, on its ellipse at Galle's moment,
    beside Galle's place; and DE441's Neptune there. Range: the step's share, from the fits
    refitted at half the step (A5.29, an estimate)."""
    rows = []
    run = neptune.precomputed()
    for axis, best in neptune.best_by_axis(run["family"] + run["other_axes"]).items():
        rows.append((f"The best fit at a = {axis} AU (range estimated)", _place(best["at_galle_deg"], FAMILY_STEP), GALLE))
    _, _, of_date = predictions.neptune_longitude("galle")
    rows.append(("DE441's Neptune at Galle's moment", decimal(repr(of_date), DIMENSIONLESS), GALLE))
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
    """Each circle's place for the unseen planet on 1847 Jan 1.0, and Le Verrier's, beside Galle's
    planet carried to that day; DE441's Neptune beside Galle's place of 23 September. The range
    is the run's truncation, estimated (A5.29)."""
    run = predictions.precomputed("uranus")
    shift = run["precession_1847_deg"]
    rows = []
    for radius, fit in run["unseen_planet"].items():
        coarse, fine = fit["h"]["longitude_j2000_deg"], fit["half"]["longitude_j2000_deg"]
        place = _place(fine + shift, max(abs(coarse - fine) / 3, 1e-9))
        rows.append((f"Newton's law, an unseen planet on a circle of {radius} AU (range estimated)", place, CARRIED))
    le_verrier = PREDICTIONS["Le Verrier's true heliocentric longitude of the planet, 1 January 1847, in degrees"]
    rows.append(("Le Verrier's printed place (31 August 1846)", le_verrier.value, CARRIED))
    _, _, of_date = predictions.neptune_longitude("1847")
    rows.append(("DE441's Neptune, 1 January 1847", decimal(repr(of_date), DIMENSIONLESS), CARRIED))
    _, _, of_date = predictions.neptune_longitude("galle")
    rows.append(("DE441's Neptune at Galle's moment", decimal(repr(of_date), DIMENSIONLESS), GALLE))
    return rows


NEPTUNE_PRESETS = [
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
        "LE_VERRIERS_PLANET",
        "Le Verrier's planet, run as printed",
        "Le Verrier's elements of 31 August 1846 give his printed 326 deg 32' within a minute "
        "of arc and meet Galle's planet within 0.89 degrees; run with Uranus from 1690 they take "
        "its stray from 16.9 to 9.8 arcseconds rms.",
        le_verriers_planet,
        focus="Le Verrier's planet",
        view="solid",
        strobe=None,
        tier=5,
        evidence=le_verrier_evidence,
    ),
    Preset(
        "ADAMS_PLANET",
        "Adams's planet, run as printed",
        "Adams's planet of October 1845 lies 1.84 degrees ahead of Galle's place, his second of "
        "September 1846 2.56 degrees ahead; run with Uranus from 1690 they leave 14.8 and 12.2 "
        "arcseconds rms, Le Verrier's 9.8.",
        adams_planet,
        focus="Adams's planet (1845)",
        view="solid",
        strobe=None,
        tier=5,
        evidence=adams_evidence,
    ),
    Preset(
        "NEPTUNE_INVERSE_PROBLEM",
        "The inverse problem: where, and how far",
        "Fits with the eccentricity free from 24 first guesses: at 30 to 38.4 AU every best fit "
        "leaves 0.42 to 0.53 arcseconds and puts the planet within 3.6 degrees of Neptune in 1822; "
        "by 1846 the places spread over 9.9 degrees.",
        inverse_problem,
        focus="Neptune",
        view="solid",
        strobe=None,
        tier=5,
        evidence=inverse_evidence,
    ),
]
