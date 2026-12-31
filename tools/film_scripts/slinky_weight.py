"""The falling slinky with a weight at its end, from the preset HANGING_SLINKY_WITH_WEIGHT: a
slinky of 20 coils, 0.215 kg and 1 N/m (a model), with a 0.1 kg weight at its end, hung from a
ceiling over a floor 1 m below the weight. Its top spring is taken away at t = 0. Beside it a
rigid twin of the same total mass is released at the same time: the news of the release, which
reaches the weight only as the collapse front does, against the twin's fall at once (A5 relaxed).

Render with:
    python tools/figures_cli/film.py tools/film_scripts/slinky_weight.py --out /Users/brokencryptex/Desktop/renderings/2026-10-19_slinky_weight
"""

PRESET = "HANGING_SLINKY_WITH_WEIGHT"

SHOTS = {
    "fps": 30,
    "size": (1920, 1080),
    "shots": [
        {"layout": "slinky weight", "clock": (0.0, 0.58), "seconds": 28},  # the release to landing
    ],
    "captions": [
        (0.0, "A slinky of 20 coils hangs from a ceiling, with a 0.1 kg weight at its end. Its top "
              "spring is taken away, and the slinky is let go."),  # fmt: skip
        (6.0, "The top races down. The weight has not moved."),
        (12.0, "The news of the release runs down the coils, and the coils that have heard it fall "
               "into a stack."),  # fmt: skip
        (16.3, "The weight starts to fall when the front reaches it. The twin beside it fell from "
               "the start."),  # fmt: skip
        (21.8, "The rigid twin of the same total mass lands first, on the floor 1 m below."),
        (27.0, "The weight lands. The floor is a line here: the preset does not stop the weight at "
               "it."),  # fmt: skip
    ],
    "stills": [0.5, 16.3, 21.8, 27.0],
}
