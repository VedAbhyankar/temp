"""Time run backwards: six copies of one gas of 100 argon-like discs, each turned round at its
own moment from 10 to 80 ps and stopped at 160 ps, filmed from the preset REVERSED_GAS.

Render with:
    python tools/figures_cli/film.py tools/film_scripts/reversed_gas.py --out ~/Desktop/renderings/2026-10-19_reversed_gas
"""

PRESET = "REVERSED_GAS"

SHOTS = {
    "fps": 30,
    "size": (1920, 1080),
    "shots": [
        {"layout": "reversed gas", "clock": (0.0, 4e-11), "seconds": 8},  # the first turns
        {"layout": "reversed gas", "clock": (4e-11, 1e-10), "seconds": 11},  # the middle turns
        {"layout": "reversed gas", "clock": (1e-10, 1.6e-10), "seconds": 9},  # the late turns
        {"layout": "reversed gas", "clock": (1.6e-10, 1.6e-10), "seconds": 2},  # the last returns
    ],
    "captions": [
        (0.0, "Six copies of one gas: 100 argon-like discs at 273.15 K, each place proven to a "
              "range far smaller than a disc."),  # fmt: skip
        (2.0, "The discs meet and the gas mixes. The first copy is turned round at 10 ps: every "
              "velocity reversed, so it runs backwards."),  # fmt: skip
        (4.4, "The copy turned at 10 ps is home at 20 ps: its discs are back on their rings, and "
              "most are white again."),  # fmt: skip
        (16.0, "The copies turned at 10 to 40 ps are home, and fewer of their discs are proven "
               "home the later the turn."),  # fmt: skip
        (28.5, "The copies turned at 60 and 80 ps come home only in part: a disc whose proof is "
               "gone misses its start."),  # fmt: skip
    ],
    "stills": [4.5, 16.5, 23.0, 29.5],
}
