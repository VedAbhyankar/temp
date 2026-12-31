"""The falling slinky, from the preset FALLING_SLINKY: a slinky of 20 coils let go at its top, and
its bottom, which hangs still until the news of the release reaches it, beside a rigid body
that falls at once (Cross and Wheatland 2012; Calkin 1993).

Render with:
    python tools/figures_cli/film.py tools/film_scripts/slinky.py --out ~/Desktop/renderings/2026-10-19_slinky
"""

PRESET = "FALLING_SLINKY"

SHOTS = {
    "fps": 30,
    "size": (1920, 1080),
    "shots": [
        {"layout": "slinky", "clock": (0.0, 0.35), "seconds": 24},  # the release to the stop
    ],
    "captions": [
        (0.0, "A slinky of 20 coils hangs from its top. The top spring is taken away, and the "
              "slinky is let go."),  # fmt: skip
        (6.0, "The top races down. The bottom has not moved."),
        (16.0, "The news of the release travels down the coils. The bottom waits for it."),
        (21.0, "The bottom moves when the news reaches it, at the dashed line. The rigid body "
               "beside it fell from the start."),  # fmt: skip
    ],
    "stills": [0.5, 6.5, 19.5, 23.5],
}
