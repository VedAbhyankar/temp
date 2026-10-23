"""Tier 5's presets on a centred planet: its oblateness (A5.46) and its turning (A5.45).

- PARKING_ORBIT_NODE_DRIFT: Apollo 11's parking orbit, a = 6 562.8 km at 32.52 degrees, about
  an oblate Earth: the node turns west at 7.60 degrees a day; about a sphere it stays.
- SUN_SYNCHRONOUS_ORBIT: a circular orbit 700 km above the equator, tilted so that J2 turns
  its node east at 0.9856 degrees a day, the mean Sun's pace.
- LAUNCH_SITE_SPEED: Pad 39A at liftoff, carried east by the Earth's turning at
  Omega r cos(latitude) = 408.63 m/s, read in the inertial frame and in the Earth's.
- EAGLES_DESCENT_ORBIT: Eagle's descent orbit insertion, 23.29 m/s retrograde for 30 s at
  56.4 nmi above a point-mass Moon, and the half orbit down to the pericynthion.

Each build function calls the Scene's public methods and nothing else. Derivation:
docs/tier_notes/tier5.md, "The oblate Earth: J2" and "The turning Earth: a frame centred on
the planet".
"""

import math

from engine.tier0_kinematics_scalar.quantity import (
    DIMENSIONLESS,
    METRE,
    METRE_PER_SECOND,
    SECOND,
    Quantity,
    decimal,
)
from engine.tier1_vectors import angles
from engine.tier1_vectors.vector import Vector2, Vector3
from engine.tier2_dynamics.units import KILOGRAM, NEWTON
from engine.tier5_gravitation import calculus, oblate
from engine.tier6_rotation import nodes
from engine.tier5_gravitation.fields import PlanetField
from engine.tier5_gravitation.units import (
    EARTH_EQUATORIAL_RADIUS,
    EARTH_GM,
    EARTH_J2,
    EARTH_RADIUS,
    MOON_GM,
    MOON_RADIUS,
)
from simulation.data import Measurement
from simulation.datasets.mission_orbits import MISSION_ORBITS
from simulation.presets.evidence import named
from simulation.presets.preset import Preset

DAY = decimal("86400", SECOND)
PARKING_A = decimal("6562.8e3", METRE)  # docs/plans/mission.md, item 9
PARKING_TILT = angles.degrees(decimal("32.52", DIMENSIONLESS))
SSO_HEIGHT = decimal("700e3", METRE)  # above the equatorial radius, a choice
TROPICAL_YEAR = MISSION_ORBITS["the mean tropical year, days"].value * DAY
SUN_PACE = 2.0 * angles.PI / TROPICAL_YEAR  # the mean Sun's eastward pace, rad/s
PAD_LATITUDE = angles.degrees(MISSION_ORBITS["DM.2 liftoff geocentric latitude, degrees"].value)
PAD_LONGITUDE = angles.degrees(MISSION_ORBITS["DM.2 liftoff longitude, degrees east"].value)
# WGS 84 (NIMA TR8350.2, 2000): a = 6 378 137 m, 1/f = 298.257223563. The ellipsoid's radius at
# geocentric latitude psi is a b / sqrt(b^2 cos^2 psi + a^2 sin^2 psi), b = a (1 - f): 6 373 265.8
# m at the pad's 28.4470 degrees. The pad stands about 14 m above it (TO_READ), 2 mm/s of speed.
WGS84_A, WGS84_F = 6378137.0, 1.0 / 298.257223563


def pad_radius():
    """The WGS 84 ellipsoid's geocentric radius at the pad's latitude, in m."""
    a, b = WGS84_A, WGS84_A * (1.0 - WGS84_F)
    psi = math.radians(MISSION_ORBITS["DM.2 liftoff geocentric latitude, degrees"].value.value)
    reach = a * b / math.sqrt((b * math.cos(psi)) ** 2 + (a * math.sin(psi)) ** 2)
    return Quantity(reach, METRE, radius=0.05)  # the formula in binary64, to 5 cm


def _circle_speed(a):
    """A circle's speed at the node on the equator, v^2 = r |g(r)|, J2's pull included."""
    pull = PlanetField("earth", 3, "potential", centred=True, degree=2).field_at(
        Vector3(a, 0.0 * METRE, 0.0 * METRE)
    )
    return calculus.sqrt(a * pull.magnitude())


def _node_orbit(scene, a, tilt, step):
    scene.set_axes(3)
    scene.set_step_size(decimal(step, SECOND))
    scene.set_integrator("velocity verlet")
    scene.set_planet("earth", centred=True)
    scene.set_oblateness(2)
    scene.set_formulation("planet", "potential")  # -grad phi by the calculus's gradient (A5.18)
    speed = _circle_speed(a)
    body = scene.add_body(
        "Satellite",
        x=Vector3(a, 0.0 * METRE, 0.0 * METRE),
        v=Vector3(0.0 * METRE_PER_SECOND, speed * angles.cos(tilt), speed * angles.sin(tilt)),
        mass=decimal("1000", KILOGRAM),
    )
    scene.stop_when(scene.watch_position(body.id, 0.0 * METRE, axis=2))  # the next node


def parking_orbit_node_drift(scene):
    _node_orbit(scene, PARKING_A, PARKING_TILT, "2.5")


def sun_synchronous_tilt():
    """cos i = -Omega_dot / ((3/2) n J2 (a_E/a)^2) for the mean Sun's pace (A5.46)."""
    a = EARTH_EQUATORIAL_RADIUS + SSO_HEIGHT
    return oblate.inclination_for(SUN_PACE, EARTH_GM, a, EARTH_J2, EARTH_EQUATORIAL_RADIUS)


def sun_synchronous_orbit(scene):
    _node_orbit(scene, EARTH_EQUATORIAL_RADIUS + SSO_HEIGHT, sun_synchronous_tilt(), "2.5")


def _node_rate_read(scene, a, tilt):
    """The run's node rate, from its start to the node it stopped at (nodes.read_turn)."""
    body = named(scene, "Satellite")
    trace = scene.trace(body.id)
    start = (
        Vector3(*(Quantity(trace.column("x", k)[0], METRE) for k in range(3))),
        Vector3(*(Quantity(trace.column("v", k)[0], METRE_PER_SECOND) for k in range(3))),
    )
    turn = nodes.read_turn(
        start, (body.particle.x, body.particle.v), EARTH_GM, EARTH_J2, EARTH_EQUATORIAL_RADIUS,
        tilt,
    )  # fmt: skip
    return turn / scene.time


def node_rate_theory(a, tilt):
    return oblate.nodal_rate(EARTH_GM, a, tilt, EARTH_J2, EARTH_EQUATORIAL_RADIUS)


def launch_site_speed(scene):
    scene.set_axes(3)
    scene.set_step_size(decimal("1", SECOND))
    scene.set_integrator("velocity verlet")
    scene.set_planet("earth", turning=True, centred=True)
    x, v = scene.ground_place(PAD_LATITUDE, PAD_LONGITUDE, pad_radius() - EARTH_RADIUS)
    pad = scene.add_body("Pad 39A", x=x, v=v, mass=decimal("1", KILOGRAM))
    scene.unregister("planet", pad.id)  # free of the pull and of the ground: it moves straight
    scene.stop_at_time(decimal("1", SECOND))


def _launch_evidence(scene):
    pad = named(scene, "Pad 39A")
    return [
        ("the Earth's turning, Omega r cos(latitude), WGS 84 radius",
         _speed_now(pad), MISSION_ORBITS["DM.3 liftoff space-fixed speed"]),
    ]  # fmt: skip


def _speed_now(body):
    return body.particle.v.magnitude()


MOON_DOI_HEIGHT = MISSION_ORBITS["DM.28 DOI altitude"].value
DOI_SPEED = MISSION_ORBITS["DM.28 DOI speed"].value
DOI_DELTA_V = MISSION_ORBITS["DM.28 DOI delta-v"].value
DOI_BURN = decimal("30", SECOND)


def eagles_descent_orbit(scene):
    scene.set_axes(2)
    scene.set_step_size(decimal("2", SECOND))
    scene.set_integrator("velocity verlet")
    scene.set_planet("moon", centred=True)
    eagle = scene.add_body(
        "Eagle",
        x=Vector2(MOON_RADIUS + MOON_DOI_HEIGHT, 0.0 * METRE),
        v=Vector2(0.0 * METRE_PER_SECOND, DOI_SPEED),
        mass=decimal("1", KILOGRAM),  # stands for Eagle: the burn is given by its delta-v
    )
    push = (DOI_DELTA_V / DOI_BURN) * decimal("1", KILOGRAM)  # retrograde, 0.776 N on 1 kg
    scene.set_force(eagle.id, "descent engine", Vector2(0.0 * NEWTON, -(push / NEWTON) * NEWTON))
    scene.schedule_force(eagle.id, DOI_BURN, "descent engine", None)
    scene.stop_when(scene.watch_position(eagle.id, 0.0 * METRE, axis=1))  # half an orbit on


def pericynthion_height(scene):
    """The run's closest approach to the centre, less the Moon's mean radius, from its trace."""
    eagle = named(scene, "Eagle")
    trace = scene.trace(eagle.id)
    xs, ys = trace.column("x", 0), trace.column("x", 1)
    k = min(range(len(xs)), key=lambda i: xs[i] * xs[i] + ys[i] * ys[i])
    radius = max(trace.radii("x", 0)[k], trace.radii("x", 1)[k])
    reach = Quantity(math.hypot(xs[k], ys[k]), METRE, radius=2.0 * radius)
    return reach - MOON_RADIUS


def _eagle_evidence(scene):
    height = pericynthion_height(scene)
    return [
        ("point-mass Moon, mean radius 1 737.4 km: pericynthion height", height,
         MISSION_ORBITS["DM.28 pericynthion altitude, three readings"]),
    ]  # fmt: skip


def sun_pace():
    """The mean Sun's eastward pace in degrees a day, 360 over the tropical year, a
    Measurement: sigma = 360 sigma_T / T^2 (docs/guides/data.md, a figure converted in code)."""
    year = MISSION_ORBITS["the mean tropical year, days"]
    turn = decimal("360", DIMENSIONLESS)
    return Measurement(
        "the mean Sun's pace, 360 degrees a tropical year, deg/day",
        turn / year.value,
        turn * year.sigma / (year.value * year.value),
        year.source,
        note="from 365.24219 days of 86 400 s",
        basis=year.basis,
    )


def _sun_synchronous_evidence(scene):
    """The run's node rate, once it has reached its next node, beside the mean Sun's measured
    pace (A0.40). The formula's rate is no evidence: the tilt was chosen by it to meet the pace."""
    if scene.time.value <= 0.0:  # the run's rate is read from its start to its next node
        return []
    a, tilt = EARTH_EQUATORIAL_RADIUS + SSO_HEIGHT, sun_synchronous_tilt()
    return [("degree-2 field, velocity Verlet, the run's node from h = x x v",
             _per_day(_node_rate_read(scene, a, tilt)), sun_pace())]  # fmt: skip


def _per_day(rate):
    return rate * DAY * (180.0 / angles.PI)


_TIER = 5

TIER5_OBLATE_PRESETS = [
    Preset(
        "PARKING_ORBIT_NODE_DRIFT",
        "The parking orbit's node",
        "Apollo 11's parking orbit about an oblate Earth: J2's pull toward the equator's bulge turns the orbit's node west at 7.60 degrees a day, 0.84 degrees between insertion and the burn to the Moon; about a sphere it stays put.",
        parking_orbit_node_drift,
        focus="Satellite",
        view="solid",
        tier=_TIER,
    ),
    Preset(
        "SUN_SYNCHRONOUS_ORBIT",
        "A sun-synchronous orbit",
        "A circular orbit 700 km above the equator, tilted to 98.19 degrees so that J2 turns its node east at 0.9856 degrees a day, keeping pace with the mean Sun: the orbit faces the Sun the same way all year.",
        sun_synchronous_orbit,
        focus="Satellite",
        view="solid",
        tier=_TIER,
        evidence=_sun_synchronous_evidence,
    ),
    Preset(
        "LAUNCH_SITE_SPEED",
        "The pad's eastward speed",
        "Pad 39A at 28.447 degrees, 6 373.27 km from the Earth's centre, carried east by the Earth's turning at Omega r cos(latitude) = 408.63 m/s, against the record's 408.65 m/s at liftoff; in the Earth's frame the pad is at rest.",
        launch_site_speed,
        focus="Pad 39A",
        view="solid",
        tier=_TIER,
        evidence=_launch_evidence,
    ),
    Preset(
        "EAGLES_DESCENT_ORBIT",
        "Eagle's descent orbit",
        "Eagle's descent orbit insertion about a point-mass Moon: 23.29 m/s retrograde for 30 s at 56.4 nmi, and half a Hohmann ellipse down to the pericynthion.",
        eagles_descent_orbit,
        focus="Eagle",
        view="plane",
        tier=_TIER,
        evidence=_eagle_evidence,
    ),
]
