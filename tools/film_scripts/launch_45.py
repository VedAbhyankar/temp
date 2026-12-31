"""A ball launched at 45 degrees, from the preset LAUNCH_45: 20 m/s at 45 degrees from the ground, in the Earth's own
pull, drawn on its two axes by the plane layout, with its trail.

Render with:
    python tools/figures_cli/film.py tools/film_scripts/launch_45.py --out ~/Desktop/renderings/2026-12-02_launch_45

The same film is written in the language as worlds/films/LAUNCH_45.scene (python tools/world.py render).
"""

PRESET = "LAUNCH_45"

SHOTS = {
    "fps": 30,
    "size": (1280, 720),
    "shots": [
        {"layout": "plane", "clock": (0.0, 2.9), "seconds": 6},  # the launch to the landing
    ],
    "captions": [
        (0.0, "A ball leaves the ground at 20 m/s, 45 degrees above the horizontal."),
        (3.0, "It rises while its upward speed lasts, and falls under the Earth's pull."),
    ],
    "stills": [0.5, 3.0, 5.5],
}
