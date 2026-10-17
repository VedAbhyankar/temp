"""Tier 19's presets: the Sun as a polytrope, and Eddington's limit for the Sun and for a 100 solar-mass star.

Both are calculator presets. A ball of gas in hydrostatic equilibrium and a luminosity at which radiation balances gravity
are closed forms with no motion in them, so each scene holds one body at rest and stops after one second. The numbers in each
explainer are the engine's, read from structure.py and eddington.py, and the records in engine/tier19_stars/units.py.
"""

from engine.tier0_kinematics_scalar.quantity import (
    METRE,
    METRE_PER_SECOND,
    SECOND,
    decimal,
)
from engine.tier19_stars.eddington import eddington_luminosity
from engine.tier19_stars.saha import balmer_peak
from engine.tier19_stars.structure import ball, mean_molecular_weight, uniform_ball
from engine.tier19_stars.units import (
    SOLAR_CENTRAL_HELIUM,
    SOLAR_CENTRAL_HYDROGEN,
    SOLAR_CENTRAL_METALS,
    SOLAR_INITIAL_HELIUM,
    SOLAR_INITIAL_HYDROGEN,
    SOLAR_INITIAL_METALS,
    SOLAR_LUMINOSITY,
    SOLAR_MASS,
    SOLAR_RADIUS,
)
from simulation.presets.preset import Preset

TICK = decimal("1", SECOND)
# One composition for mu and kappa: the standard solar model's zero-age X, Y, Z (BP2001, Table 5). A polytrope is
# chemically uniform, so its single mu is the uniform zero-age Sun's; the present centre's (X_c = 0.34) is shown beside it.
SUN_HYDROGEN_FRACTION = SOLAR_INITIAL_HYDROGEN  # X_init = 0.7077 (A19.2)
SUN_MEAN_MOLECULAR_WEIGHT = mean_molecular_weight(
    SOLAR_INITIAL_HYDROGEN, SOLAR_INITIAL_HELIUM, SOLAR_INITIAL_METALS
)  # mu_init = 0.6135
SUN_CENTRAL_MEAN_MOLECULAR_WEIGHT = mean_molecular_weight(
    SOLAR_CENTRAL_HYDROGEN, SOLAR_CENTRAL_HELIUM, SOLAR_CENTRAL_METALS
)  # mu_c = 0.8549, the present centre's
ILLUSTRATIVE_MASSIVE_LUMINOSITY = 1e6  # W/L_sun: an illustrative figure for a very massive main-sequence star; it is unmeasured.
MASSIVE_STAR = 100.0  # solar masses


def _at_rest(scene, name):
    """One body at rest with no acceleration, named for the object the explainer describes: the sandbox has something to
    show, and the structure or the luminosity is a closed form whose motion plays no part in it."""
    scene.set_step_size(TICK)
    scene.add_object(name, decimal("0", METRE), decimal("0", METRE_PER_SECOND),
                     decimal("0", METRE_PER_SECOND / SECOND))  # fmt: skip
    scene.stop_at_time(decimal("1", SECOND))  # a positive horizon, for the lessons' previews


def sun_as_a_polytrope(scene):
    _at_rest(scene, "The Sun, as a gas ball at rest")


def eddington_limit(scene):
    _at_rest(scene, "The Sun at Eddington's limit")


def sun_structure(n, mu=SUN_MEAN_MOLECULAR_WEIGHT):
    """The Sun's ball of ideal gas in the polytrope of index n, by default at the zero-age mean molecular weight."""
    if n == 0:
        return uniform_ball(SOLAR_MASS, SOLAR_RADIUS, mu)
    return ball(n, SOLAR_MASS, SOLAR_RADIUS, mu)


def sun_eddington_luminosity():
    return eddington_luminosity(SOLAR_MASS, SUN_HYDROGEN_FRACTION)


def massive_eddington_luminosity():
    return eddington_luminosity(MASSIVE_STAR * SOLAR_MASS, SUN_HYDROGEN_FRACTION)


SUN_AS_A_POLYTROPE = Preset(
    "SUN_AS_A_POLYTROPE",
    "The Sun as a polytrope",
    "The Sun's mass and radius in three balls of ideal gas: uniform, n = 1.5 and Eddington's n = 3. The central "
    "temperature of the n = 3 model is 1.20 × 10⁷ K against 1.57 × 10⁷ K in the standard solar model.",
    sun_as_a_polytrope,
    focus=None,
    view="systems",
    tier=19,
)
EDDINGTON_LIMIT = Preset(
    "EDDINGTON_LIMIT",
    "Eddington's limit for the Sun and for a 100 solar-mass star",
    "The luminosity at which electron scattering's radiation pressure balances gravity: 3.82 × 10⁴ solar luminosities "
    "for the Sun, and a hundredfold more for a 100 solar-mass star, against the Sun's own luminosity.",
    eddington_limit,
    focus=None,
    view="systems",
    tier=19,
)
BALMER_TRIGGER_PRESSURE = 20.0  # N/m²: the electron pressure of the calculator, illustrative (labelled in the explainer)
BALMER_SCAN = (4000.0, 11000.0, 10.0)  # K: from the cool atmosphere to A19.3's limit near 11 200 K, in steps of 10 K


def balmer_peak_result():
    """The temperature at which the n = 2 share of hydrogen peaks at the calculator's electron pressure, and that share."""
    return balmer_peak(BALMER_TRIGGER_PRESSURE, *BALMER_SCAN)


def balmer_peak_run(scene):
    _at_rest(scene, "Hydrogen's n = 2 share, at the atmosphere's peak")


BALMER_PEAK = Preset(
    "BALMER_PEAK",
    "The Balmer lines' peak, and Saha's ionisation of hydrogen",
    "The share of hydrogen atoms in the second level peaks near 9870 K, where Saha's equation takes neutral hydrogen "
    "away: Boltzmann's excitation alone rises with the temperature, with no peak.",
    balmer_peak_run,
    focus=None,
    view="systems",
    tier=19,
)
TIER19_PRESETS = [SUN_AS_A_POLYTROPE, EDDINGTON_LIMIT, BALMER_PEAK]
