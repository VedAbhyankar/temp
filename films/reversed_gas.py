"""Time run backwards: six copies of one gas of 100 argon-like discs, each turned round at its
own moment from 10 to 80 ps and stopped at 160 ps, filmed from the preset REVERSED_GAS.

Render with:
    python tools/film.py films/reversed_gas.py --out ~/Desktop/renderings/2026-10-19_reversed_gas
"""

PRESET = "REVERSED_GAS"

SHOTS = {
    "fps": 30,
    "size": (1920, 1080),
    "shots": [
        {"layout": "reversed gas", "clock": (0.0, 4e-11), "seconds": 8},  # the first turns
        {"layout": "reversed gas", "clock": (4e-11, 1e-10), "seconds": 11},  # the middle turns
        {"layout": "reversed gas", "clock": (1e-10, 1.6e-10), "seconds": 11},  # the late turns
    ],
    "captions": [
        (0.0, "Six copies of one gas: 100 argon-like discs at 273.15 K, each place proven to a "
              "range far smaller than a disc."),  # fmt: skip
        (2.0, "The discs meet and the gas mixes. The first copy is turned round at 10 ps: every "
              "velocity reversed."),  # fmt: skip
        (4.4, "Turned at 10 ps, it is back at its start by 20 ps, and its discs are white again."),
        (15.0, "Past a few meetings per disc the proof gives out: the red discs have lost their "
               "place's proof."),  # fmt: skip
        (23.5, "Turned at 60 ps, the copy is not back at 120 ps: its discs miss their starts by "
               "several diameters."),  # fmt: skip
    ],
    "stills": [4.5, 15.0, 23.5, 29.0],
}
