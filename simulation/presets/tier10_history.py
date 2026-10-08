"""Tier 10's historical presets: pendulums on the turning Earth, Shinbrot's chaos, Reich's fall.

Each reproduces one experiment at the sizes its source prints (docs/DATA.md; the datasets
FOUCAULT_1851, CHAOS and EASTWARD_FALL) and sets the run beside the record. A figure the source
does not print is chosen, and the preset's explainer says so. Derivations: docs/tier_notes/tier10.md.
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
)
from engine.tier2_dynamics.units import KILOGRAM
from simulation import readings
from simulation.datasets import find
from simulation.presets.preset import Preset

RATE = DIMENSIONLESS / SECOND
PER_SECOND = Dimension(time=-1)
EARTH_SPIN = 7.292115e-5  # rad/s, the sidereal rate (IERS Conventions 2010, Table 1.2)
OBSERVATOIRE = find("FOUCAULT_1851")["The Observatoire's latitude, degrees north"].value


def _radians(degrees):
    """A latitude or an angle given in degrees, as a dimensionless quantity in radians."""
    return decimal(f"{math.radians(float(degrees)):.16g}", DIMENSIONLESS)


def _turning_points(trajectory):
    """Each turning point of a swing (the distance from the bottom greatest), as (t, [x, z]),
    on the parabola through the three logged samples about it."""
    found, history = [], []
    dt = trajectory["times"][1] - trajectory["times"][0]
    for t, q in zip(trajectory["times"], trajectory["q"]):
        history.append((t, q, math.hypot(*q)))
        if len(history) >= 3 and history[-2][2] >= max(history[-1][2], history[-3][2]):
            (_, qa, ra), (tb, qb, rb), (_, qc, rc) = history[-3:]
            u = 0.5 * (ra - rc) / (ra - 2.0 * rb + rc)
            q = [b + u * (c - a) / 2 + u * u * (a - 2 * b + c) / 2 for a, b, c in zip(qa, qb, qc)]
            found.append((tb + u * dt, q))
    return found


def plane_rate(trajectory):
    """The turning of a pendulum's plane in rad/s, positive anticlockwise seen from above: the
    least-squares slope in time of the direction from one turning point to the next."""
    points = _turning_points(trajectory)
    times, angles = [], []
    for (t1, q1), (t2, q2) in zip(points, points[1:]):
        times.append(0.5 * (t1 + t2))
        angles.append(math.atan2(q2[1] - q1[1], q2[0] - q1[0]))
    angles = [(a - angles[0] + math.pi / 2) % math.pi - math.pi / 2 for a in angles]
    mt, ma = sum(times) / len(times), sum(angles) / len(angles)
    rise = sum((t - mt) * (a - ma) for t, a in zip(times, angles))
    return rise / sum((t - mt) ** 2 for t in times)


def foucaults_cellar(scene):
    scene.set_axes(3)
    scene.set_step_size(decimal("0.02", SECOND))
    scene.set_planet("earth", turning=True, latitude=_radians(OBSERVATOIRE.value))
    start = ([decimal("0.6", METRE), decimal("0", METRE)], [0.0 * METRE_PER_SECOND] * 2)
    wire = {"length": decimal("2", METRE), "mass": decimal("5", KILOGRAM)}
    scene.add_lagrangian_system("Cellar pendulum", "foucault pendulum", start, wire)
    scene.set_system_integrator("Cellar pendulum", "rk4")
    scene.stop_at_time(decimal("100", SECOND))


def cellar_evidence(scene):
    """The run's turning of the plane beside Foucault's bound of under a full turn in a day."""
    limit = find("FOUCAULT_1851")["Foucault's cave: the plane's turning, below a full turn in 24 hours"]
    rate = plane_rate(readings.trajectory(scene, "Cellar pendulum"))
    return [("Newton's laws on the turning Earth", Quantity(abs(rate), PER_SECOND), limit)]


GRONINGEN = "53.2189"  # degrees north (the city's, an input; the thesis prints no latitude read)


def kamerlingh_onnes_1879(scene):
    scene.set_axes(3)
    scene.set_step_size(decimal("0.02", SECOND))
    scene.set_planet("earth", turning=True, latitude=_radians(GRONINGEN))
    wire = {"length": decimal("1.5", METRE), "mass": decimal("5", KILOGRAM)}
    from_rest = ([decimal("0.3", METRE), decimal("0", METRE)], [0.0 * METRE_PER_SECOND] * 2)
    scene.add_lagrangian_system("Let go from rest", "foucault pendulum", from_rest, wire)
    stars_rest = ([decimal("0.3", METRE), decimal("0", METRE)],
                  [0.0 * METRE_PER_SECOND, decimal("-1.7521e-5", METRE_PER_SECOND)])  # fmt: skip
    scene.add_lagrangian_system("Let go at rest among the stars", "foucault pendulum", stars_rest, wire)
    for name in ("Let go from rest", "Let go at rest among the stars"):
        scene.set_system_integrator(name, "rk4")
    scene.stop_at_time(decimal("100", SECOND))


def shinbrots_double_pendulum(scene):
    scene.set_step_size(decimal("0.001", SECOND))
    start = ([Quantity(math.radians(141.7)), Quantity(math.radians(169.8))], [0.0 * RATE] * 2)
    scene.add_lagrangian_system("Pendulum", "double pendulum", start, {"length": decimal("0.2794", METRE)})
    scene.set_system_integrator("Pendulum", "rk4")
    scene.add_twin("Twin", "Pendulum", "theta_1", 1e-9)
    scene.stop_at_time(decimal("5", SECOND))


def growth_rate(scene, low=1e-8, high=1e-2):
    """lambda: the slope of ln(separation) in time over the stretch where the twins' separation
    lies between `low` and `high`, by least squares, in 1/s."""
    [row] = readings.twins(scene)
    points = [(t, math.log(s)) for t, s in row["history"] if low <= s <= high]
    mt = sum(t for t, _ in points) / len(points)
    ml = sum(v for _, v in points) / len(points)
    return sum((t - mt) * (v - ml) for t, v in points) / sum((t - mt) ** 2 for t, _ in points)


def shinbrot_evidence(scene):
    """The twins' growth rate beside Shinbrot's measured lambda and his own simulation."""
    chaos = find("CHAOS")
    rate = Quantity(growth_rate(scene), PER_SECOND)
    return [
        ("A double pendulum of equal bobs on equal rods", rate, chaos["Shinbrot's double pendulum, lambda"]),
        ("A double pendulum of equal bobs on equal rods", rate, chaos["Shinbrot's simulation, lambda"]),
    ]


FREIBERG, HARVARD = "50.92", "42.38"  # degrees north: inputs, the sites' places


def reichs_mine_shaft(scene):
    scene.set_axes(3)
    scene.set_step_size(decimal("0.005", SECOND))
    scene.set_planet("earth", turning=True, latitude=_radians(FREIBERG))
    for name, height, latitude in (("Reich's ball", "158.5", FREIBERG), ("Hall's ball", "23", HARVARD)):
        start = ([decimal("0", METRE), decimal(height, METRE), decimal("0", METRE)], [0.0 * METRE_PER_SECOND] * 3)
        scene.add_lagrangian_system(name, "eastward fall", start, {"latitude": _radians(latitude)})
        scene.set_system_integrator(name, "rk4")
    scene.stop_at_time(decimal("5.8", SECOND))


def landing(scene, name):
    """The ball's place (east, up, north) when its height passes zero, by linear interpolation
    between the two logged steps about it."""
    run = readings.trajectory(scene, name)
    points = list(zip(run["times"], run["q"]))
    for (t1, a), (t2, b) in zip(points, points[1:]):
        if a[1] > 0.0 >= b[1]:
            u = a[1] / (a[1] - b[1])
            return t1 + u * (t2 - t1), [x + u * (y - x) for x, y in zip(a, b)]
    raise ValueError(f"{name} has not reached the bottom")


def reich_evidence(scene):
    """The run's eastward deflection at the bottom beside the two summaries' means."""
    table = find("EASTWARD_FALL")
    rows = []
    for name, label in (("Reich's ball", "Reich's mean eastward deflection"),
                        ("Hall's ball", "Hall's mean eastward deflection")):  # fmt: skip
        _, place = landing(scene, name)
        rows.append(("Coriolis's force from L", Quantity(place[0], METRE), table[label]))
    return rows


TIER10_HISTORY_PRESETS = [
    Preset(
        "FOUCAULTS_CELLAR",
        "Foucault's pendulum in his cellar",
        "A 5 kg sphere on a 2 m wire, swung 17.5 degrees at Paris on the turning Earth, in the "
        "cellar of February 1851: its plane turns clockwise, below the full turn in 24 hours "
        "that his note reports.",
        foucaults_cellar,
        focus="Cellar pendulum",
        view="systems",
        tier=10,
        evidence=cellar_evidence,
    ),
    Preset(
        "KAMERLINGH_ONNES_1879",
        "Kamerlingh Onnes's short pendulum",
        "A 1.5 m pendulum at Groningen, 53.2189 degrees N, let go from rest and let go at rest "
        "among the stars: the first carries Airy's ellipse, which turns against the Earth's "
        "turning and takes 1.5% from the sine law at a swing of 0.3 m.",
        kamerlingh_onnes_1879,
        focus="Let go from rest",
        view="systems",
        tier=10,
    ),
    Preset(
        "SHINBROTS_DOUBLE_PENDULUM",
        "Shinbrot's double pendulum",
        "A double pendulum let go at 141.7 and 169.8 degrees, the angles of Shinbrot's first "
        "trial, with a twin a billionth of a radian away: the twins part as e^(lambda t), "
        "lambda read beside the measured 7.5 +- 1.5 per second.",
        shinbrots_double_pendulum,
        focus="Pendulum",
        view="systems",
        tier=10,
        evidence=shinbrot_evidence,
    ),
    Preset(
        "REICH_MINE_SHAFT",
        "Reich's ball down a mine shaft",
        "A ball let go at rest 158.5 m up the Freiberg shaft lands east of the plumb line on "
        "the turning Earth, as does Hall's ball from 23 m at Harvard: the deflections follow "
        "from L, beside the figures their summaries print.",
        reichs_mine_shaft,
        focus="Reich's ball",
        view="systems",
        tier=10,
        evidence=reich_evidence,
    ),
]
