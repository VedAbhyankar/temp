"""Tier 6's presets of bodies turning in three axes: a racket that flips over its intermediate
axis, Poinsot's three polhodes, Toutatis's tumble, the Moon's free libration and the
precession of the equinoxes (Tier 6 re-opened, A6.15 to A6.21).

Each build function calls the Scene's public methods and nothing else, so its explainer can
show the very same code. Figures come from simulation/datasets/rotation_in_space.py and
constants.py; a chosen figure is labelled chosen where it is set.
"""

import functools
import math

from mathematics.core.quantity import METRE, SECOND, Quantity, decimal, sqrt
from mathematics.geometry.vector import Vector3
from physics.rotation.space import Ellipsoid
from mathematics.core.units_rotation import RADIAN_PER_SECOND
from simulation.mixins import bodies_in_space
from simulation.mixins.bodies_in_space import Orbiter
from simulation.datasets import find
from simulation.presets.programs import from_programs

DATA = find("ROTATION_IN_SPACE")
EARTH_GM = find("GRAVITATION")["Earth's GM"].value
EARTH_SPIN = decimal("7.292115e-5", RADIAN_PER_SECOND)  # IERS Conventions (2010), Table 1.2
EARTH_RADIUS = decimal("6378136.6", METRE)  # IERS Conventions (2010), Table 1.1, a_E
AU = decimal("1.49597870700e11", METRE)  # IERS Conventions (2010), Table 1.1
RPS = RADIAN_PER_SECOND
ZERO = Quantity(0.0)
UNIT_X = Vector3(Quantity(1.0), ZERO, ZERO)
UNIT_Z = Vector3(ZERO, ZERO, Quantity(1.0))


def _spin(w1, w2, w3):
    return Vector3(w1 * (1.0 / SECOND), w2 * (1.0 / SECOND), w3 * (1.0 / SECOND))


def _racket_shape():
    """A racket-shaped ellipsoid: 0.34, 0.14 and 0.012 m semi-axes (chosen figures)."""
    return Ellipsoid(decimal("0.34", METRE), decimal("0.14", METRE), decimal("0.012", METRE))


@functools.lru_cache(maxsize=4)
def toutatis_spin(ratio, roll_days):
    """The spin, along the long, middle and short axes in rad/s, of a uniform ellipsoid of
    Toutatis's sides whose roll about its long axis takes `roll_days` and whose long axis
    circles L once in ratio times as long: found by bisection on L²/(2E), nominal values."""
    a, b, c = 2.30, 1.20, 0.96
    moments = (b * b + c * c, c * c + a * a, a * a + b * b)
    low, high = moments[0] * 1.0001, moments[1] * 0.9999
    for _ in range(60):
        d = 0.5 * (low + high)
        roll, rate = _roll_and_circling(moments, d)
        if 2.0 * math.pi / rate / roll > ratio:
            low = d
        else:
            high = d
    roll, _ = _roll_and_circling(moments, d)
    scale = roll / (roll_days * 86400.0)  # the periods scale as 1/|L|
    w = _start_spin(moments, d)
    return tuple(x * scale for x in w)


def _start_spin(moments, d):
    """ω with |L| = 1 and L²/(2E) = d, its middle component zero."""
    i1, _, i3 = moments
    energy = 1.0 / (2.0 * d)
    w3sq = (1.0 - 2.0 * energy * i1) / (i3 * (i3 - i1))
    return (math.sqrt((2.0 * energy - i3 * w3sq) / i1), 0.0, math.sqrt(w3sq))


def _roll_and_circling(moments, d, per_turn=4000):
    """The polhode's period and the mean rate of the long axis round L, |L| = 1, by a float
    Runge-Kutta run over one period (Landau and Lifshitz §37: dφ/dt for the long axis)."""
    i1, i2, i3 = moments
    w = list(_start_spin(moments, d))

    def rates(w):
        return ((i2 - i3) * w[1] * w[2] / i1, (i3 - i1) * w[2] * w[0] / i2,
                (i1 - i2) * w[0] * w[1] / i3)  # fmt: skip

    def circling(w):
        return (i2 * w[1] ** 2 + i3 * w[2] ** 2) / (i2**2 * w[1] ** 2 + i3**2 * w[2] ** 2)

    h = 2.0 * math.pi / w[0] / per_turn
    t = phi = 0.0
    crossings = 0
    while True:
        k1 = rates(w)
        k2 = rates([w[i] + 0.5 * h * k1[i] for i in range(3)])
        k3 = rates([w[i] + 0.5 * h * k2[i] for i in range(3)])
        k4 = rates([w[i] + h * k3[i] for i in range(3)])
        new = [w[i] + h / 6.0 * (k1[i] + 2 * k2[i] + 2 * k3[i] + k4[i]) for i in range(3)]
        middle = [(w[i] + new[i]) * 0.5 for i in range(3)]
        step_phi = h / 6.0 * (circling(w) + 4.0 * circling(middle) + circling(new))
        if w[1] * new[1] < 0.0:
            crossings += 1
            if crossings == 2:  # the middle spin's second change of sign closes the period
                share = w[1] / (w[1] - new[1])
                t, phi = t + share * h, phi + share * step_phi
                return t, phi / t
        t, phi, w = t + h, phi + step_phi, new


def _moon_orbit():
    """The Earth seen from the Moon: a point of the Earth's GM on a circle at the sidereal
    month, at the radius Kepler's third law gives for the Earth and Moon together."""
    month = DATA["The Moon's sidereal month"].value
    mu = DATA["The Moon-Earth mass ratio"].value
    n = 2.0 * math.pi / month.value * RPS
    total = EARTH_GM * (1.0 + mu)
    radius = Quantity((total.value / n.value**2) ** (1.0 / 3.0), METRE)
    return n, Orbiter("Earth", EARTH_GM, radius, n)


def _earths_torquers():
    sun_gm = DATA["The Sun's GM"].value
    mu = DATA["The Moon-Earth mass ratio"].value
    year_rate = sqrt((sun_gm + EARTH_GM * (1.0 + mu)) / (AU * AU * AU))
    sun = Orbiter("Sun", sun_gm, AU, year_rate)
    _, earth = _moon_orbit()
    moon = Orbiter("Moon", EARTH_GM * mu, earth.radius, earth.rate)
    return [sun, moon]


def _toutatis_evidence(scene):
    """The uniform ellipsoid's two periods beside Hudson and Ostro's (both inputs read back)."""
    system = scene.system("Toutatis")
    rows = [("A uniform ellipsoid, its state set by both periods: the polhode (calculator)",
             bodies_in_space.calculator(system)["polhode period"],
             DATA["Toutatis's period about its long axis"])]  # fmt: skip
    run = bodies_in_space.measured(system).get("long axis round L")
    if run is not None:
        rows.append(("The same: the long axis round L, read from the run",
                     Quantity(run[0], SECOND, run[1]),
                     DATA["Toutatis's long axis round L, the average period"]))  # fmt: skip
    return rows


def _moon_evidence(scene):
    """The small swing of a rigid Moon on a circle beside the laser data's free libration."""
    found = bodies_in_space.calculator(scene.system("Moon"))
    measured = DATA["The Moon's free libration in longitude, the period"]
    return [("A rigid Moon on a circle, pulled by the Earth's own GM",
             found["small swing, the Earth's own pull"], measured),
            ("The same with n squared for GM / r^3 (the textbook form)",
             found["small swing, n for the pull"], measured)]  # fmt: skip


def _precession_evidence(scene):
    """The averaged precession of a rigid Earth beside IERS's rate and Hipparchus's bound."""
    rate = abs(bodies_in_space.calculator(scene.system("Earth"))["precession rate"])
    theory = "A rigid Earth of IERS's H, the Sun and the Moon on circles in the ecliptic"
    return [(theory, rate, DATA["The precession of the equator, its rate at J2000.0"]),
            (theory, rate,
             DATA["Hipparchus: the equinoxes move not less than 1/100 degree a year"])]  # fmt: skip


TIER6_3D_PRESETS = from_programs(
    6, ("TENNIS_RACKET_FLIP", "POINSOT_CONSTRUCTION", "TOUTATIS_TUMBLES", "MOON_LIBRATION", "PRECESSION_OF_THE_EQUINOXES")
)
