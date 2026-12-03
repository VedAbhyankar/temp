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

from simulation.presets.programs import from_programs


TIER5_THOUGHT_PRESETS = from_programs(
    5,
    (
        "NEWTONS_CANNON",
        "TROJAN_ASTEROID",
        "GRAVITATIONAL_SLINGSHOT",
        "MOON_AROUND_THE_SUN",
    ),
)
