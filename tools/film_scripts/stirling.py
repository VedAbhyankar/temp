"""Stirling's engine without a regenerator, filmed: the preset STIRLING_ENGINE on its own clock.

Render with:
    python tools/figures_cli/film.py tools/film_scripts/stirling.py --out ~/Desktop/renderings/2026-10-19_stirling_engine
"""

PRESET = "STIRLING_ENGINE"

SHOTS = {
    "fps": 30,
    "size": (1920, 1080),
    "shots": [
        {"layout": "heat engine", "clock": (0.0, 1.8e-6), "seconds": 12},  # the first turn
        {"layout": "heat engine", "clock": (1.8e-6, 7.2e-6), "seconds": 22},  # turns 2 to 4
        {"layout": "heat engine", "clock": (7.2e-6, 7.2e-6), "seconds": 6},  # the readouts
    ],
    "captions": [
        (0.0, "Stirling's cycle between 600 K and 300 K: two isotherms, and two legs at fixed volume."),
        (4.0, "The end wall glows by the bath the gas is in contact with on the leg now."),
        (8.0, "Molecules move along the axis only. Their heights are spread for the picture."),
        (12.0, "Turns 2 to 4: each finished turn's efficiency is set against the quasi-static cycle's."),
        (26.0, "The P-V loop: the run's path over the quasi-static cycle, from the engine's records."),
        (34.0, "Each turn's efficiency, read from the run, beside the quasi-static cycle's and Carnot's bound."),
    ],
    "stills": [6.0, 22.0, 38.0],
}
