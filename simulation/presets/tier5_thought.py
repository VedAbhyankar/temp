"""Tier 5's thought experiments: Newton's cannon, a Trojan, a slingshot, the Moon's path.

Newton fires his cannon level from a mountain 100 km high at 3, 6, 7.9 and
11.2 km/s: the first two fall to the ground, 467 km and 1341 km away, the third
falls round the Earth for ever, and the fourth leaves it. An asteroid set 60
degrees ahead of Jupiter on Jupiter's own circle keeps that place for a Jupiter
year, where the Sun's and Jupiter's pulls and the turning of the pair balance;
one set 90 degrees ahead does not. A probe swinging round a moving planet leaves faster
than it came, by the planet's motion: its energy changes, and the
system's is kept. The Moon, pulled twice as hard by the Sun as by the Earth, runs a
path round the Sun that never loops. Each build function calls the Scene's
public methods and nothing else, written out in full so its explainer can show
the very same code.
"""

from engine.tier0_kinematics_scalar.quantity import (
    METRE,
    METRE_PER_SECOND,
    SECOND,
    decimal,
)
from engine.tier1_vectors.vector import Vector2
from engine.tier2_dynamics.units import KILOGRAM
from engine.tier5_gravitation.units import (
    EARTH_GM,
    EARTH_RADIUS,
    JUPITER_GM,
    MOON_GM,
    MOON_RADIUS,
    SUN_GM,
)
from simulation.presets.preset import Preset


def newtons_cannon(scene):
    scene.set_axes(2)
    scene.set_step_size(decimal("0.5", SECOND))
    scene.set_integrator("velocity verlet")
    scene.set_gravitation(True)
    scene.add_body(
        "Earth",
        x=Vector2(0.0 * METRE, -EARTH_RADIUS),
        v=Vector2(0.0 * METRE_PER_SECOND, 0.0 * METRE_PER_SECOND),
        gm=EARTH_GM,
        radius=EARTH_RADIUS,
    )
    balls = []
    for speed, height in (
        ("3000", "100000"),
        ("6000", "100010"),
        ("7900", "100020"),
        ("11200", "100030"),
    ):
        balls.append(
            scene.add_body(
                f"Shot at {speed} m/s",
                x=Vector2(0.0 * METRE, decimal(height, METRE)),
                v=Vector2(decimal(speed, METRE_PER_SECOND), 0.0 * METRE_PER_SECOND),
                mass=decimal("1", KILOGRAM),
            )
        )
    scene.watch_position(balls[0].id, decimal("-17111.5", METRE), axis=1)
    scene.stop_when(scene.watch_position(balls[1].id, decimal("-140660.3", METRE), axis=1))


def trojan_asteroid(scene):
    scene.set_axes(2)
    scene.set_step_size(decimal("864000", SECOND))
    scene.set_integrator("velocity verlet")
    scene.set_gravitation(True)
    # chosen: the two asteroids are test masses of 1e18 kg each
    for name, x, y, vx, vy, pull in (
        ("Sun", "-7.422408682e8", "0", "0", "-12.4544838", SUN_GM),
        ("Jupiter", "7.778277591e11", "0", "0", "13051.61658", JUPITER_GM),
        ("Trojan at L4", "3.885427591e11", "6.742613986e11", "-11313.81742", "6519.58105", "1e18"),
        (
            "Asteroid 90 degrees ahead",
            "-7.422408682e8",
            "7.7857e11",
            "-13057.84234",
            "-12.4544838",
            "1e18",
        ),
    ):
        scene.add_body(
            name,
            x=Vector2(decimal(x, METRE), decimal(y, METRE)),
            v=Vector2(decimal(vx, METRE_PER_SECOND), decimal(vy, METRE_PER_SECOND)),
            **({"gm": pull} if not isinstance(pull, str) else {"mass": decimal(pull, KILOGRAM)}),
        )
    scene.stop_at_time(decimal("374400000", SECOND))


def gravitational_slingshot(scene):
    scene.set_axes(2)
    scene.set_step_size(decimal("50", SECOND))
    scene.set_integrator("velocity verlet")
    scene.set_gravitation(True)
    scene.add_body(
        "Planet",
        x=Vector2(0.0 * METRE, 0.0 * METRE),
        v=Vector2(decimal("-13000", METRE_PER_SECOND), 0.0 * METRE_PER_SECOND),
        gm=JUPITER_GM,
        radius=decimal("69911000", METRE),  # chosen: Jupiter's mean radius, 69911 km, unverified (Archinal et al. 2018, CMDA 130, 22, doi 10.1007/s10569-017-9805-5)
    )
    scene.add_body(
        "Probe",
        x=Vector2(decimal("-1.5e9", METRE), decimal("-2.406e8", METRE)),
        v=Vector2(decimal("10000", METRE_PER_SECOND), 0.0 * METRE_PER_SECOND),
        mass=decimal("800", KILOGRAM),
    )
    scene.stop_at_time(decimal("140000", SECOND))


def moon_around_the_sun(scene):
    scene.set_axes(2)
    scene.set_step_size(decimal("3600", SECOND))
    scene.set_integrator("velocity verlet")
    scene.set_gravitation(True)
    for name, x, vy, pull, radius in (
        ("Sun", "0", "0", SUN_GM, decimal("695700000", METRE)),  # the IAU 2015 nominal radius, defined
        ("Earth", "1.496e11", "29780", EARTH_GM, EARTH_RADIUS),
        ("Moon", "1.499844e11", "30802", MOON_GM, MOON_RADIUS),
    ):
        scene.add_body(
            name,
            x=Vector2(decimal(x, METRE), 0.0 * METRE),
            v=Vector2(0.0 * METRE_PER_SECOND, decimal(vy, METRE_PER_SECOND)),
            gm=pull,
            radius=radius,
        )
    scene.stop_at_time(decimal("2551443", SECOND))


TIER5_THOUGHT_PRESETS = [
    Preset(
        "NEWTONS_CANNON",
        "Newton's cannon",
        "Shots fired level from a mountain 100 km high in the Earth's pull: 3 km/s lands "
        "467 km away and 6 km/s 1341 km away, while 7.9 km/s falls round the Earth and "
        "11.2 km/s, above the 11.1 km/s of escape there, leaves it.",
        newtons_cannon,
        focus="Shot at 7900 m/s",
        view="plane",
        tier=5,
    ),
    Preset(
        "TROJAN_ASTEROID",
        "A Trojan asteroid",
        "An asteroid 60 degrees ahead of Jupiter, at the Lagrange point L4, keeps its place "
        "for a Jupiter year, at 60.05 degrees; one set 90 degrees ahead on the same circle "
        "drifts 2 degrees back toward Jupiter and 6 million km outward.",
        trojan_asteroid,
        focus="Trojan at L4",
        view="plane",
        tier=5,
    ),
    Preset(
        "GRAVITATIONAL_SLINGSHOT",
        "A gravitational slingshot",
        "A probe at 10 km/s swings round a Jupiter-like planet moving the other way at "
        "13 km/s and climbs away at 27.2 km/s: far from the planet it came in at 6.0 km/s "
        "and leaves at 24.8 km/s, while its speed in the planet's frame, 19.03 km/s far "
        "away, is the same before and after.",
        gravitational_slingshot,
        focus="Probe",
        view="plane",
        tier=5,
    ),
    Preset(
        "MOON_AROUND_THE_SUN",
        "The Moon's path round the Sun",
        "The Sun pulls the Moon 2.2 times as hard as the Earth does, and over one month the "
        "Moon's path round the Sun bends toward the Sun at every step: it never loops.",
        moon_around_the_sun,
        focus="Moon",
        view="plane",
        tier=5,
    ),
]
