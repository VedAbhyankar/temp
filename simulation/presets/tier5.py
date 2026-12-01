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
    METRE_PER_SECOND,
    METRE_PER_SECOND_SQUARED,
    SECOND,
    Quantity,
    decimal,
)
from mathematics.angles import PI
from mathematics.vector import Vector2
from mathematics.units_dynamics import KILOGRAM, NEWTON
from physics.gravitation.units import EARTH_GM, EARTH_RADIUS, G
from simulation.datasets.density import DENSITY, WATER
from simulation.datasets.moon_test import NEWTON_MOON, newton_distance
from simulation.datasets.planets import ORBITS
from simulation.presets.evidence import named
from simulation.presets.preset import Preset
from simulation.presets.saved_runs import SavedRun


def verlet_energy_kept(scene):
    scene.set_axes(2)
    scene.set_step_size(decimal("0.1", SECOND))
    scene.set_integrator("velocity verlet")
    scene.set_gravity(
        Vector2(0.0 * METRE_PER_SECOND_SQUARED, decimal("-9.8", METRE_PER_SECOND_SQUARED))
    )
    scene.add_body(
        "Ball",
        x=Vector2(0.0 * METRE, decimal("490", METRE)),
        v=Vector2(0.0 * METRE_PER_SECOND, 0.0 * METRE_PER_SECOND),
        mass=decimal("1", KILOGRAM),
    )
    scene.stop_at_time(decimal("10", SECOND))


def symplectic_fall(scene):
    scene.set_axes(2)
    scene.set_step_size(decimal("0.1", SECOND))
    scene.set_integrator("symplectic euler")
    scene.set_gravity(
        Vector2(0.0 * METRE_PER_SECOND_SQUARED, decimal("-9.8", METRE_PER_SECOND_SQUARED))
    )
    ball = scene.add_body(
        "Ball",
        x=Vector2(0.0 * METRE, decimal("490", METRE)),
        v=Vector2(0.0 * METRE_PER_SECOND, 0.0 * METRE_PER_SECOND),
        mass=decimal("1", KILOGRAM),
    )
    scene.watch_position(ball.id, 0.0 * METRE, axis=1)
    scene.stop_at_time(decimal("10", SECOND))


def satellite_verlet(scene):
    scene.set_axes(2)
    scene.set_step_size(decimal("60", SECOND))
    scene.set_integrator("velocity verlet")
    scene.set_gravitation(True)
    scene.add_body(
        "Earth",
        x=Vector2(0.0 * METRE, 0.0 * METRE),
        v=Vector2(0.0 * METRE_PER_SECOND, 0.0 * METRE_PER_SECOND),
        mass=decimal("5.972e24", KILOGRAM),
        radius=decimal("6371000", METRE),
    )
    scene.add_body(
        "Satellite",
        x=Vector2(decimal("7136570", METRE), 0.0 * METRE),
        v=Vector2(0.0 * METRE_PER_SECOND, decimal("7473.4", METRE_PER_SECOND)),
        mass=decimal("1000", KILOGRAM),
    )
    scene.stop_at_time(decimal("18000", SECOND))


def orbit_in_components(scene):
    scene.set_axes(2)
    scene.set_step_size(decimal("10", SECOND))
    scene.set_integrator("velocity verlet")
    scene.set_gravitation(True)
    scene.add_body(
        "Earth",
        x=Vector2(0.0 * METRE, 0.0 * METRE),
        v=Vector2(0.0 * METRE_PER_SECOND, 0.0 * METRE_PER_SECOND),
        mass=decimal("5.972e24", KILOGRAM),
        radius=decimal("6371000", METRE),
    )
    scene.add_body(
        "Satellite",
        x=Vector2(decimal("7136570", METRE), 0.0 * METRE),
        v=Vector2(0.0 * METRE_PER_SECOND, decimal("7473.4", METRE_PER_SECOND)),
        mass=decimal("1000", KILOGRAM),
    )
    scene.stop_at_time(decimal("6000", SECOND))


def satellite_symplectic(scene):
    scene.set_axes(2)
    scene.set_step_size(decimal("60", SECOND))
    scene.set_integrator("symplectic euler")
    scene.set_gravitation(True)
    scene.add_body(
        "Earth",
        x=Vector2(0.0 * METRE, 0.0 * METRE),
        v=Vector2(0.0 * METRE_PER_SECOND, 0.0 * METRE_PER_SECOND),
        mass=decimal("5.972e24", KILOGRAM),
        radius=decimal("6371000", METRE),
    )
    scene.add_body(
        "Satellite",
        x=Vector2(decimal("7136570", METRE), 0.0 * METRE),
        v=Vector2(0.0 * METRE_PER_SECOND, decimal("7473.4", METRE_PER_SECOND)),
        mass=decimal("1000", KILOGRAM),
    )
    scene.stop_at_time(decimal("18000", SECOND))


def satellite_euler(scene):
    scene.set_axes(2)
    scene.set_step_size(decimal("60", SECOND))
    scene.set_integrator("explicit euler")
    scene.set_gravitation(True)
    scene.add_body(
        "Earth",
        x=Vector2(0.0 * METRE, 0.0 * METRE),
        v=Vector2(0.0 * METRE_PER_SECOND, 0.0 * METRE_PER_SECOND),
        mass=decimal("5.972e24", KILOGRAM),
        radius=decimal("6371000", METRE),
    )
    scene.add_body(
        "Satellite",
        x=Vector2(decimal("7136570", METRE), 0.0 * METRE),
        v=Vector2(0.0 * METRE_PER_SECOND, decimal("7473.4", METRE_PER_SECOND)),
        mass=decimal("1000", KILOGRAM),
    )
    scene.stop_at_time(decimal("18000", SECOND))


def mercury_ellipse(scene):
    scene.set_axes(2)
    scene.set_step_size(decimal("7200", SECOND))
    scene.set_integrator("velocity verlet")
    scene.set_gravitation(True)
    scene.add_body(
        "Sun",
        x=Vector2(0.0 * METRE, 0.0 * METRE),
        v=Vector2(0.0 * METRE_PER_SECOND, 0.0 * METRE_PER_SECOND),
        mass=decimal("1.989e30", KILOGRAM),
        radius=decimal("695700000", METRE),
    )
    mercury = scene.add_body(
        "Mercury",
        x=Vector2(decimal("4.6e10", METRE), 0.0 * METRE),
        v=Vector2(0.0 * METRE_PER_SECOND, decimal("58980", METRE_PER_SECOND)),
        mass=decimal("3.301e23", KILOGRAM),
    )
    scene.watch_position(mercury.id, 0.0 * METRE, axis=1)
    scene.stop_at_time(decimal("7603200", SECOND))


def escape_speed(scene):
    scene.set_axes(2)
    scene.set_step_size(decimal("10", SECOND))
    scene.set_integrator("velocity verlet")
    scene.set_gravitation(True)
    scene.add_body(
        "Earth",
        x=Vector2(0.0 * METRE, 0.0 * METRE),
        v=Vector2(0.0 * METRE_PER_SECOND, 0.0 * METRE_PER_SECOND),
        mass=decimal("5.972e24", KILOGRAM),
        radius=decimal("6371000", METRE),
    )
    scene.add_body(
        "Fast probe",
        x=Vector2(0.0 * METRE, decimal("6371000", METRE)),
        v=Vector2(0.0 * METRE_PER_SECOND, decimal("11185.978", METRE_PER_SECOND)),
        mass=decimal("1000", KILOGRAM),
    )
    slow = scene.add_body(
        "Slow probe",
        x=Vector2(0.0 * METRE, decimal("-6371000", METRE)),
        v=Vector2(0.0 * METRE_PER_SECOND, decimal("-10000", METRE_PER_SECOND)),
        mass=decimal("1000", KILOGRAM),
    )
    scene.stop_when(scene.watch_velocity(slow.id, 0.0 * METRE_PER_SECOND, axis=1))


def binary_stars(scene):
    scene.set_axes(2)
    scene.set_step_size(decimal("86400", SECOND))
    scene.set_integrator("velocity verlet")
    scene.set_gravitation(True)
    for name, side in (("Star A", "-"), ("Star B", "")):
        scene.add_body(
            name,
            x=Vector2(decimal(side + "7.48e10", METRE), 0.0 * METRE),
            v=Vector2(0.0 * METRE_PER_SECOND, decimal(side + "21064", METRE_PER_SECOND)),
            mass=decimal("1.989e30", KILOGRAM),
        )
    scene.stop_at_time(decimal("22377600", SECOND))


def earth_and_moon(scene):
    scene.set_axes(2)
    scene.set_step_size(decimal("3600", SECOND))
    scene.set_integrator("velocity verlet")
    scene.set_gravitation(True)
    scene.add_body(
        "Earth",
        x=Vector2(0.0 * METRE, 0.0 * METRE),
        v=Vector2(0.0 * METRE_PER_SECOND, 0.0 * METRE_PER_SECOND),
        mass=decimal("5.972e24", KILOGRAM),
        radius=decimal("6371000", METRE),
    )
    scene.add_body(
        "Moon",
        x=Vector2(decimal("3.844e8", METRE), 0.0 * METRE),
        v=Vector2(0.0 * METRE_PER_SECOND, decimal("1024.53", METRE_PER_SECOND)),
        mass=decimal("7.342e22", KILOGRAM),
        radius=decimal("1737400", METRE),
    )
    scene.stop_at_time(decimal("2358000", SECOND))


def figure_eight(scene):
    scene.set_axes(2)
    scene.set_step_size(decimal("0.01", SECOND))
    scene.set_integrator("velocity verlet")
    scene.set_gravitation(True)
    for name, x, y, vx, vy in (
        ("Body A", "0.97000436", "-0.24308753", "0.466203685", "0.43236573"),
        ("Body B", "-0.97000436", "0.24308753", "0.466203685", "0.43236573"),
        ("Body C", "0", "0", "-0.93240737", "-0.86473146"),
    ):
        scene.add_body(
            name,
            x=Vector2(decimal(x, METRE), decimal(y, METRE)),
            v=Vector2(decimal(vx, METRE_PER_SECOND), decimal(vy, METRE_PER_SECOND)),
            mass=decimal("14982844643", KILOGRAM),
        )
    scene.stop_at_time(decimal("6.33", SECOND))


def fall_from_the_moons_distance(scene):
    scene.set_axes(2)
    scene.set_step_size(decimal("120", SECOND))
    scene.set_integrator("velocity verlet")
    scene.set_gravitation(True)
    scene.add_body(
        "Earth",
        x=Vector2(0.0 * METRE, 0.0 * METRE),
        v=Vector2(0.0 * METRE_PER_SECOND, 0.0 * METRE_PER_SECOND),
        mass=decimal("5.972e24", KILOGRAM),
        radius=decimal("6371000", METRE),
    )
    probe = scene.add_body(
        "Probe",
        x=Vector2(decimal("3.844e8", METRE), 0.0 * METRE),
        v=Vector2(0.0 * METRE_PER_SECOND, 0.0 * METRE_PER_SECOND),
        mass=decimal("1000", KILOGRAM),
    )
    scene.watch_position(probe.id, decimal("1.922e8", METRE), axis=0)
    scene.stop_when(scene.watch_position(probe.id, decimal("42164000", METRE), axis=0))


def balls_pull_as_they_fall(scene):
    scene.set_axes(2)
    scene.set_step_size(decimal("0.01", SECOND))
    scene.set_integrator("velocity verlet")
    scene.set_gravitation(True)
    scene.set_planet("earth")
    for name, x in (("Left ball", "-0.5"), ("Right ball", "0.5")):
        ball = scene.add_body(
            name,
            x=Vector2(decimal(x, METRE), decimal("20", METRE)),
            v=Vector2(0.0 * METRE_PER_SECOND, 0.0 * METRE_PER_SECOND),
            mass=decimal("1000", KILOGRAM),
        )
    scene.stop_when(scene.watch_position(ball.id, 0.0 * METRE, axis=1))


def orbit_raising_burn(scene):
    scene.set_axes(2)
    scene.set_step_size(decimal("10", SECOND))
    scene.set_integrator("velocity verlet")
    scene.set_gravitation(True)
    scene.add_body(
        "Earth",
        x=Vector2(0.0 * METRE, 0.0 * METRE),
        v=Vector2(0.0 * METRE_PER_SECOND, 0.0 * METRE_PER_SECOND),
        mass=decimal("5.972e24", KILOGRAM),
        radius=decimal("6371000", METRE),
    )
    satellite = scene.add_body(
        "Satellite",
        x=Vector2(decimal("7136570", METRE), 0.0 * METRE),
        v=Vector2(0.0 * METRE_PER_SECOND, decimal("7473.4", METRE_PER_SECOND)),
        mass=decimal("1000", KILOGRAM),
    )
    scene.set_force(satellite.id, "engine", Vector2(0.0 * NEWTON, decimal("23000", NEWTON)))
    scene.schedule_force(satellite.id, decimal("100", SECOND), "engine", None)
    scene.stop_when(scene.watch_position(satellite.id, 0.0 * METRE, axis=1))


def taxicab_orbit_by_potential(scene):
    scene.set_axes(2)
    scene.set_step_size(decimal("0.005", SECOND))
    scene.set_integrator("velocity verlet")
    scene.set_metric("manhattan")
    scene.set_gravitation(True)
    scene.set_formulation("gravitation", "potential")
    scene.add_body(
        "Planet",
        x=Vector2(0.0 * METRE, 0.0 * METRE),
        v=Vector2(0.0 * METRE_PER_SECOND, 0.0 * METRE_PER_SECOND),
        mass=decimal("1e12", KILOGRAM),
    )
    scene.add_body(
        "Moon",
        x=Vector2(decimal("6", METRE), decimal("8", METRE)),
        v=Vector2(decimal("-2.06677", METRE_PER_SECOND), decimal("1.55008", METRE_PER_SECOND)),
        mass=decimal("1", KILOGRAM),
    )
    scene.stop_at_time(decimal("16", SECOND))


def taxicab_orbit_by_force(scene):
    scene.set_axes(2)
    scene.set_step_size(decimal("0.005", SECOND))
    scene.set_integrator("velocity verlet")
    scene.set_metric("manhattan")
    scene.set_gravitation(True)
    scene.set_formulation("gravitation", "force")
    scene.add_body(
        "Planet",
        x=Vector2(0.0 * METRE, 0.0 * METRE),
        v=Vector2(0.0 * METRE_PER_SECOND, 0.0 * METRE_PER_SECOND),
        mass=decimal("1e12", KILOGRAM),
    )
    scene.add_body(
        "Moon",
        x=Vector2(decimal("6", METRE), decimal("8", METRE)),
        v=Vector2(decimal("-2.06677", METRE_PER_SECOND), decimal("1.55008", METRE_PER_SECOND)),
        mass=decimal("1", KILOGRAM),
    )
    scene.stop_at_time(decimal("16", SECOND))


def euclidean_orbit_by_potential(scene):
    scene.set_axes(2)
    scene.set_step_size(decimal("0.005", SECOND))
    scene.set_integrator("velocity verlet")
    scene.set_gravitation(True)
    scene.set_formulation("gravitation", "potential")
    scene.add_body(
        "Planet",
        x=Vector2(0.0 * METRE, 0.0 * METRE),
        v=Vector2(0.0 * METRE_PER_SECOND, 0.0 * METRE_PER_SECOND),
        mass=decimal("1e12", KILOGRAM),
    )
    scene.add_body(
        "Moon",
        x=Vector2(decimal("6", METRE), decimal("8", METRE)),
        v=Vector2(decimal("-2.06677", METRE_PER_SECOND), decimal("1.55008", METRE_PER_SECOND)),
        mass=decimal("1", KILOGRAM),
    )
    scene.stop_at_time(decimal("12.16", SECOND))


def field_with_members(scene):
    scene.set_axes(2)
    scene.set_step_size(decimal("0.001", SECOND))
    scene.set_planet("earth")
    scene.add_body(
        "Ball in the field",
        x=Vector2(0.0 * METRE, decimal("20", METRE)),
        v=Vector2(decimal("3", METRE_PER_SECOND), 0.0 * METRE_PER_SECOND),
        mass=decimal("1", KILOGRAM),
    )
    floating = scene.add_body(
        "Ball out of it",
        x=Vector2(0.0 * METRE, decimal("15", METRE)),
        v=Vector2(decimal("3", METRE_PER_SECOND), 0.0 * METRE_PER_SECOND),
        mass=decimal("1", KILOGRAM),
    )
    scene.unregister("planet", floating.id)
    scene.stop_at_time(decimal("2", SECOND))


def field_turned_off(scene):
    scene.set_axes(2)
    scene.set_step_size(decimal("0.001", SECOND))
    scene.set_planet("earth")
    scene.add_body(
        "Ball",
        x=Vector2(0.0 * METRE, 0.0 * METRE),
        v=Vector2(decimal("5", METRE_PER_SECOND), decimal("9.8", METRE_PER_SECOND)),
        mass=decimal("1", KILOGRAM),
    )
    scene.schedule_field("planet", decimal("0.5", SECOND), False)
    scene.stop_at_time(decimal("2", SECOND))


# The three orbits' full runs, 73 s, three turns of the Euclidean circle, take eight to thirteen
# minutes with the World's estimate at every step: saved, played from their files (decision 6),
# their readings kept every 0.1 s and at the moments the explainers, the notes and the book quote.
ORBIT_RUN = SavedRun(
    "73",
    moments=("0.005", "2", "6.6", "12.16", "14", "14.5", "16", "24.32", "33", "48.64", "50", "66"),
)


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


TIER5_PRESETS = [
    Preset(
        "VERLET_ENERGY_KEPT",
        "Verlet keeps the ball's energy",
        "Tier 3's trigger answered: the 1 kg ball dropped from 490 m at 0.1 s steps keeps its 4802 J to rounding under velocity Verlet, where forward Euler gained 48.02 J.",
        verlet_energy_kept,
        focus="Ball",
        view="plane",
        strobe=decimal("1", SECOND),
        tier=5,
    ),
    Preset(
        "SYMPLECTIC_FALL",
        "Symplectic Euler drops a ball",
        "The same fall under symplectic Euler: it runs ahead of the true ball by 1/2 g t dt, 4.9 m at 10 s, its energy 48.02 J low, inside its declared range.",
        symplectic_fall,
        focus="Ball",
        view="plane",
        strobe=decimal("1", SECOND),
        tier=5,
    ),
    Preset(
        "SATELLITE_VERLET",
        "A satellite under velocity Verlet",
        "A 1000 kg satellite 765 km up circles the Earth every 6000 s; stepped once a minute by velocity Verlet it keeps its circle and its energy for three orbits.",
        satellite_verlet,
        focus="Satellite",
        view="plane",
        strobe=None,
        tier=5,
    ),
    Preset(
        "ORBIT_IN_COMPONENTS",
        "A circular orbit in components",
        "A 1000 kg satellite 765 km up on a circle round the Earth: its position, velocity and acceleration turn once every 6000 s while x(t) and y(t) oscillate as a cosine and a sine, at a constant speed of 7473.4 m/s and a pull of 7.826 m/s^2.",
        orbit_in_components,
        focus="Satellite",
        view="plane",
        strobe=decimal("500", SECOND),
        tier=5,
        shows=("position", "velocity", "acceleration", "components", "time graphs"),
    ),
    Preset(
        "SATELLITE_SYMPLECTIC",
        "A satellite under symplectic Euler",
        "The same satellite under symplectic Euler: its orbit wobbles 3% in and out and its energy oscillates within each turn, with no drift from turn to turn.",
        satellite_symplectic,
        focus="Satellite",
        view="plane",
        strobe=None,
        tier=5,
    ),
    Preset(
        "SATELLITE_EULER",
        "A satellite under forward Euler",
        "The same satellite under forward Euler, the known-bad baseline: every step adds energy, and in three turns it spirals out to 15 800 km. At 8820 s the Assumptions panel flags the World's error estimate as untrusted, its premise failed, while the ranges, by then 40 000 km wide, still hold the true circle.",
        satellite_euler,
        focus="Satellite",
        view="plane",
        strobe=None,
        tier=5,
    ),
    Preset(
        "MERCURY_ELLIPSE",
        "Mercury's ellipse",
        "Mercury from perihelion, 46.0 million km at 58.98 km/s, swings out to 69.8 million km at 38.9 km/s and back in 88 days: Kepler's laws from Newton's.",
        mercury_ellipse,
        focus="Mercury",
        view="plane",
        strobe=None,
        tier=5,
        evidence=_kepler_evidence,
    ),
    Preset(
        "ESCAPE_SPEED",
        "Escape speed",
        "Two probes leave the Earth's surface: one at 11 186 m/s, the escape speed, slows forever without stopping; one at 10 000 m/s rises to 31 720 km from the centre and turns back.",
        escape_speed,
        focus="Slow probe",
        view="plane",
        strobe=None,
        tier=5,
    ),
    Preset(
        "BINARY_STARS",
        "Binary stars",
        "Two suns 1 AU apart circle their common centre at 21 064 m/s, once every 258 days.",
        binary_stars,
        focus="Star A",
        view="plane",
        strobe=None,
        tier=5,
    ),
    Preset(
        "EARTH_AND_MOON",
        "The Earth and the Moon",
        "The Moon circles the Earth in 27.28 days while the Earth swings round their common centre, 4670 km from its own, and the pair drifts on at 12.44 m/s.",
        earth_and_moon,
        focus="Moon",
        view="plane",
        strobe=None,
        tier=5,
    ),
    Preset(
        "FIGURE_EIGHT",
        "Three bodies on a figure eight",
        "Chenciner and Montgomery's three equal bodies chase one another round one figure eight, and are back where they began after 6.33 s.",
        figure_eight,
        focus="Body C",
        view="plane",
        strobe=None,
        tier=5,
    ),
    Preset(
        "FALL_FROM_THE_MOONS_DISTANCE",
        "A fall from the Moon's distance",
        "A probe at rest 384 400 km out falls straight toward the Earth: halfway in 3.97 days, and at the geostationary radius in 4.78 days, moving at 4.1 km/s.",
        fall_from_the_moons_distance,
        focus="Probe",
        view="plane",
        strobe=None,
        tier=5,
        evidence=_moon_test_evidence,
    ),
    Preset(
        "BALLS_PULL_AS_THEY_FALL",
        "Two balls pull as they fall",
        "Two 1 t balls 1 m apart fall 20 m on the Earth: their pull on each other moves each a seventh of a micrometre toward the other, and the Earth's pull, leaning toward its centre, eleven times as far.",
        balls_pull_as_they_fall,
        focus="Right ball",
        view="plane",
        strobe=None,
        tier=5,
        evidence=_cavendish_evidence,
    ),
    Preset(
        "ORBIT_RAISING_BURN",
        "An orbit-raising burn",
        "A satellite in a low orbit fires 23 kN forward for 100 s, 2300 m/s more speed, and coasts out to 41 894 km on the far side: the first half of a transfer to geostationary orbit.",
        orbit_raising_burn,
        focus="Satellite",
        view="plane",
        strobe=None,
        tier=5,
    ),
    Preset(
        "EUCLIDEAN_ORBIT",
        "A circular orbit in Euclidean space",
        "A 1 kg moon set circling a 1e12 kg planet 10 m out at 2.58347 m/s goes round once every 24.32 s, three times in its saved 73 s run, keeping its energy and its angular momentum: force law and potential agree.",
        euclidean_orbit_by_potential,
        focus="Moon",
        view="plane",
        strobe=None,
        tier=5,
        saved=ORBIT_RUN,
    ),
    Preset(
        "TAXICAB_ORBIT_BY_POTENTIAL",
        "A taxicab orbit, its force a potential's gradient",
        "The same moon in taxicab space, its force -grad of -G M m / (|dx| + |dy|): energy is kept, but the force leaves the line to the planet and the angular momentum swings between 21.5 and 36.7 kg m^2/s over its saved 73 s run.",
        taxicab_orbit_by_potential,
        focus="Moon",
        view="plane",
        strobe=None,
        tier=5,
        saved=ORBIT_RUN,
    ),
    Preset(
        "TAXICAB_ORBIT_BY_FORCE",
        "A taxicab orbit, its force a law",
        "The same moon in taxicab space, its force G M m / r^2 along the line: angular momentum is kept exactly, but the force has no potential, the energy reading moves, and over its saved 73 s run the moon climbs out to 74 m.",
        taxicab_orbit_by_force,
        focus="Moon",
        view="plane",
        strobe=None,
        tier=5,
        saved=ORBIT_RUN,
    ),
    Preset(
        "FIELD_WITH_MEMBERS",
        "A field acts on its members alone",
        "Two balls thrown level at 3 m/s: the one registered to the Earth's pull falls 19.64 m in 2 s; the one taken out of the pull's set flies straight on at its height.",
        field_with_members,
        focus="Ball in the field",
        view="plane",
        strobe=decimal("0.25", SECOND),
        tier=5,
    ),
    Preset(
        "FIELD_TURNED_OFF",
        "The field turned off mid-flight",
        "A ball thrown at (5, 9.8) m/s on the Earth, its pull turned off at 0.5 s: from (2.5, 3.672) m it goes straight on at (5, 4.890) m/s, and from then on every law is kept.",
        field_turned_off,
        focus="Ball",
        view="plane",
        strobe=decimal("0.25", SECOND),
        tier=5,
    ),
]
