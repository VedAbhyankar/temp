"""Tier 6's presets of bodies turning in three axes: a racket that flips over its intermediate
axis, Poinsot's three polhodes, Toutatis's tumble, the Moon's free libration and the
precession of the equinoxes (Tier 6 re-opened, A6.15 to A6.21).

Each build function calls the Scene's public methods and nothing else, so its explainer can
show the very same code. Figures come from simulation/datasets/rotation_in_space.py and
constants.py; a chosen figure is labelled chosen where it is set.
"""

import functools
import math

from engine.tier0_kinematics_scalar.quantity import (
    DIMENSIONLESS,
    METRE,
    SECOND,
    Quantity,
    decimal,
    sqrt,
)
from engine.tier1_vectors.vector import Vector3
from engine.tier2_dynamics.units import KILOGRAM
from engine.tier5_gravitation.units import G
from engine.tier6_rotation.space import Ellipsoid, InertiaTensor, Quaternion
from engine.tier6_rotation.units import KILOGRAM_METRE_SQUARED, RADIAN_PER_SECOND
from simulation import bodies_in_space
from simulation.bodies_in_space import Orbiter
from simulation.datasets import find
from simulation.datasets.rotation_in_space import ARCSECOND, DAY
from simulation.presets.preset import Preset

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


def tennis_racket_flip(scene):
    scene.set_axes(3)  # a body turning in three axes (A1.14)
    scene.set_step_size(decimal("0.01", SECOND))
    turns = decimal("2", DIMENSIONLESS) * 2.0 * math.pi  # two turns a second, in rad
    scene.add_body_in_space(
        "Racket", decimal("0.3", KILOGRAM), None, _spin(turns * 0.01, turns, 0.0 * turns),
        decimal("0.001", SECOND), shape=_racket_shape(), watch="flip")  # fmt: skip
    scene.stop_at_time(decimal("4", SECOND))


def poinsot_construction(scene):
    scene.set_axes(3)  # a body turning in three axes (A1.14)
    scene.set_step_size(decimal("0.05", SECOND))
    moments = tuple(decimal(k, KILOGRAM_METRE_SQUARED) for k in ("1", "2", "3"))
    starts = {  # |L| = 1 kg m^2/s for each: about axis 1, near axis 2, about axis 3
        "Near the least axis": (0.95, 0.0, (1 - 0.95**2) ** 0.5 / 3.0),
        "Near the middle axis": (0.03, 0.4995, 0.0),
        "Near the greatest axis": (0.0, 0.15, (1 - 4 * 0.15**2) ** 0.5 / 3.0),
    }
    for name, (w1, w2, w3) in starts.items():
        scene.add_body_in_space(name, decimal("1", KILOGRAM), moments,
                                _spin(Quantity(w1), Quantity(w2), Quantity(w3)),
                                decimal("0.05", SECOND), watch="flip")  # fmt: skip
    scene.stop_at_time(decimal("70", SECOND))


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


def toutatis_tumbles(scene):
    scene.set_axes(3)  # a body turning in three axes (A1.14)
    scene.set_step_size(decimal("3600", SECOND))
    sides = [DATA[f"Toutatis's {s} side"].value for s in ("long", "middle", "short")]
    shape = Ellipsoid(*(side * 0.5 for side in sides))
    roll = DATA["Toutatis's period about its long axis"].value
    circling = DATA["Toutatis's long axis round L, the average period"].value
    w = toutatis_spin(circling.value / roll.value, roll.value / 86400.0)
    # the mass, 5e13 kg, is chosen: it scales L and E together and leaves both periods alone
    scene.add_body_in_space(
        "Toutatis", decimal("5e13", KILOGRAM), None, _spin(*(Quantity(x) for x in w)),
        decimal("3600", SECOND), shape=shape, watch="tumble")  # fmt: skip
    scene.stop_at_time(DAY * 40.0)


def _moon_orbit():
    """The Earth seen from the Moon: a point of the Earth's GM on a circle at the sidereal
    month, at the radius Kepler's third law gives for the Earth and Moon together."""
    month = DATA["The Moon's sidereal month"].value
    mu = DATA["The Moon-Earth mass ratio"].value
    n = 2.0 * math.pi / month.value * RPS
    total = EARTH_GM * (1.0 + mu)
    radius = Quantity((total.value / n.value**2) ** (1.0 / 3.0), METRE)
    return n, Orbiter("Earth", EARTH_GM, radius, n)


def moon_libration(scene):
    scene.set_axes(3)  # a body turning in three axes (A1.14)
    scene.set_step_size(DAY * 2.0)
    gamma = DATA["The Moon's gamma = (B - A)/C"].value
    c = decimal("8.7e34", KILOGRAM_METRE_SQUARED)  # chosen: the swing depends on gamma alone
    moments = (c * (1.0 - gamma * 2.0), c * (1.0 - gamma), c)  # B - A = gamma C, chosen C - B
    n, earth = _moon_orbit()
    swing = DATA["The Moon's free libration in longitude, the amplitude"].value
    scene.add_body_in_space(
        "Moon", decimal("7.35e22", KILOGRAM), moments, Vector3(0.0 * n, 0.0 * n, n),
        DAY * 0.1, orientation=Quaternion.about(UNIT_Z, swing), orbiters=[earth],
        watch="swing")  # fmt: skip
    scene.stop_at_time(DAY * 1600.0)


def _earths_torquers():
    sun_gm = DATA["The Sun's GM"].value
    mu = DATA["The Moon-Earth mass ratio"].value
    year_rate = sqrt((sun_gm + EARTH_GM * (1.0 + mu)) / (AU * AU * AU))
    sun = Orbiter("Sun", sun_gm, AU, year_rate)
    _, earth = _moon_orbit()
    moon = Orbiter("Moon", EARTH_GM * mu, earth.radius, earth.rate)
    return [sun, moon]


def precession_of_the_equinoxes(scene):
    scene.set_axes(3)  # a body turning in three axes (A1.14)
    scene.set_step_size(DAY * 0.25)  # 1461 steps land on the Julian year, 365.25 days
    j2, h = DATA["The Earth's J2"].value, DATA["The Earth's dynamical flattening H"].value
    tilt = DATA["The obliquity of the ecliptic at J2000.0"].value
    mass = Quantity(EARTH_GM.value / G.value, KILOGRAM)
    moments = InertiaTensor.oblate(mass, EARTH_RADIUS, j2, h).moments  # C - A = J2 M R^2
    scene.add_body_in_space(
        "Earth", mass, moments, Vector3(0.0 * EARTH_SPIN, 0.0 * EARTH_SPIN, EARTH_SPIN),
        decimal("900", SECOND), orientation=Quaternion.about(UNIT_X, tilt),
        orbiters=_earths_torquers(), watch="pole")  # fmt: skip
    scene.stop_at_time(DAY * 365.25)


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


def _3d(key, name, description, build, focus, evidence=None):
    return Preset(key, name, description, build, focus=focus, view="solid", tier=6,
                  evidence=evidence)  # fmt: skip


TIER6_3D_PRESETS = [
    _3d("TENNIS_RACKET_FLIP", "A racket flips over its middle axis",
        "A racket spun about the axis across its strings turns its face over every half "
        "period of its polhode; its angular momentum stays fixed in space.",
        tennis_racket_flip, "Racket"),
    _3d("POINSOT_CONSTRUCTION", "Poinsot's polhodes",
        "Three bodies of moments 1, 2 and 3 kg m², each with |L| = 1: spun near the least and "
        "greatest axes they keep near them; near the middle one the spin swings far away.",
        poinsot_construction, "Near the middle axis"),
    _3d("TOUTATIS_TUMBLES", "Toutatis tumbles",
        "A uniform ellipsoid of Toutatis's sides, 4.60 by 2.40 by 1.92 km, rolling about its "
        "long axis in 5.41 days while that axis circles L in 7.35 days, with no torque.",
        toutatis_tumbles, "Toutatis", _toutatis_evidence),
    _3d("MOON_LIBRATION", "The Moon's free libration",
        "The Moon's long axis swings about the line to the Earth by 1.296 arcseconds, its "
        "period set by gamma = (B - A)/C, beside the 1056.13 days of the laser data.",
        moon_libration, "Moon", _moon_evidence),
    _3d("PRECESSION_OF_THE_EQUINOXES", "The precession of the equinoxes",
        "The Sun and the Moon pull on the Earth's bulge, and its spin axis turns round the "
        "ecliptic's pole, against the turn, at about 50 arcseconds a year.",
        precession_of_the_equinoxes, "Earth", _precession_evidence),
]  # fmt: skip
