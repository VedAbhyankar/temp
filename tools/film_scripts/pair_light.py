"""Light from a pair: a positive and a negative charge born at one place, driven round the two
halves of one circle at 0.85 c, meeting at rest on its far side, filmed from the Scene's own
calls. The field each charge carries and its light are drawn apart, from Lienard and
Wiechert's two terms.

Render with:
    python tools/figures_cli/film.py tools/film_scripts/pair_light.py --out ~/Desktop/renderings/2026-10-19_pair_light
"""

import math

from mathematics.core.quantity import SECOND, Quantity
from physics.electromagnetism.charge.units import ELEMENTARY_CHARGE
from physics.electromagnetism.fields_that_move.retarded import LIGHT, Arc

RADIUS = 1.7e-6  # m
SPEED = 0.85 * LIGHT  # m/s
RAMP = 2e-15  # s, each speed ramp
BIRTH = 1e-15  # s


def build(scene):
    scene.set_axes(2)
    scene.set_step_size(Quantity(1e-17, SECOND))
    scene.set_field_formulation("retarded")
    pair = (("positive", ELEMENTARY_CHARGE, -1), ("negative", -1 * ELEMENTARY_CHARGE, 1))
    for name, charge, sense in pair:
        scene.add_driven_charge(name, charge, Arc((0.0, 0.0, 0.0), RADIUS, math.pi, math.pi, SPEED,
                                                  RAMP, sense=sense, t0=BIRTH))  # fmt: skip


SHOTS = {
    "fps": 30,
    "size": (1920, 1080),
    "shots": [
        {"layout": "light", "clock": (0.0, 5e-15), "seconds": 5},  # birth and the first flash
        {"layout": "light", "clock": (5e-15, 2.2e-14), "seconds": 14},  # round the circle
        {"layout": "light", "clock": (2.2e-14, 4.2e-14), "seconds": 13},  # stopping, meeting
    ],
    "captions": [
        (0.0, "A positive and a negative charge, born together at one place."),
        (1.5, "Each speeds up to 0.85 c: the first flash of light runs out from the start."),
        (6.0, "Driven round one circle, each throws its light forward, along its path."),
        (12.0, "Blue is the field each charge carries with it; amber and violet are its light."),
        (19.0, "They slow and meet at rest: a second flash, and their fields cancel inside it."),
        (25.0, "Outside the flash the old field still runs on; the news of the meeting has not arrived."),
    ],
    "stills": [3.0, 10.0, 17.0, 27.0],
}
