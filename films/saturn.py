"""Saturn's rings, from the preset ICE_SPHERES_AND_SATURNS_RINGS: an ice sphere of 2.75 cm strikes
an ice floor at about 0.5 cm/s, and each rebound's restitution is read from Bridges, Hatzes and
Lin's law (A7.23). The preset holds one sphere and no cloud, so the film shows the rebounds of
one sphere; the thickness band is zero.

Render with:
    python tools/film.py films/saturn.py --out ~/Desktop/renderings/2026-10-19_saturn
"""

PRESET = "ICE_SPHERES_AND_SATURNS_RINGS"

SHOTS = {
    "fps": 30,
    "size": (1920, 1080),
    "shots": [
        {"layout": "rings", "clock": (0.0, 0.00124), "seconds": 20},  # the sphere, its impacts
    ],
    "captions": [
        (0.0, "One ice sphere, 2.75 cm in radius, on a fixed ice floor. The preset holds one "
              "sphere and no cloud."),  # fmt: skip
        (8.5, "It strikes the floor and rebounds. Its colour is its speed; the readout is the "
              "energy each contact takes."),  # fmt: skip
        (14.5, "Each contact is booked as it happens: the readout's energy lost is the sum so far, "
               "with e read from Bridges, Hatzes and Lin's law."),  # fmt: skip
        (17.5, "With one sphere the band has zero thickness: a cloud's settling is not in this "
               "world."),  # fmt: skip
    ],
    "stills": [0.5, 9.0, 15.0, 19.5],
}
