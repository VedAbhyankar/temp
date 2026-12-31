"""A point blast in a gas of 20,000 argon-sized hard discs, filmed from the Scene's own calls.

Render with:
    python tools/figures_cli/film.py tools/film_scripts/blast.py --out ~/Desktop/renderings/2026-10-19_blast
"""

from mathematics.core.quantity import METRE, SECOND, Quantity
from mathematics.geometry.vector import Vector
from mathematics.core.units_dynamics import KILOGRAM
from physics.thermodynamics.units import KELVIN


def build(scene):
    side = Quantity(85.2e-9, METRE)  # 20,000 discs of 0.34 nm at an area fraction of 0.25
    scene.set_axes(2)
    scene.set_step_size(Quantity(2e-13, SECOND))
    scene.add_gas("argon", 20000, Vector(side, side), Quantity(300.0, KELVIN),
                  Quantity(6.6335209e-26, KILOGRAM), Quantity(3.4e-10, METRE), seed=7)
    scene.set_gas_blast("argon", Quantity(6e-12, SECOND), 80, 8.0, Quantity(2e-13, SECOND))


SHOTS = {
    "fps": 30,
    "size": (1920, 1080),
    "shots": [
        {"layout": "gas blast", "clock": (0.0, 6e-12), "seconds": 3},  # the gas at rest, settling
        {"layout": "gas blast", "clock": (6e-12, 2.2e-11), "seconds": 16},  # the strong blast
        {"layout": "gas blast", "clock": (2.2e-11, 6.6e-11), "seconds": 16},  # walls, refocusing
    ],
    "captions": [
        (0.0, "20,000 hard discs at 300 K, every collision at its exact moment."),
        (3.0, "Eighty discs at the centre are given eight times the whole gas's thermal energy."),
        (9.0, "A shock runs out: a dense shell, a hot and emptied middle."),
        (19.0, "The shock meets the walls, reflects, and the echoes refocus on the centre."),
    ],
    "stills": [2.0, 10.0, 18.0, 30.0],
}
