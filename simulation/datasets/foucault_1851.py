"""Foucault's pendulum as he printed it in 1851: the sizes of his pendulums, the one bound his
cave measured on the plane's turning, and the Paris Observatory's latitude.

The note states the sine law, a prediction, and no rate in degrees an hour. The sine law is not
a measurement and has no row here; the preset gives it as the theory beside these rows. Figures
are copied as printed, in the printed units, and converted in code.
"""

from engine.tier0_kinematics_scalar.quantity import DIMENSIONLESS, METRE, Dimension, Quantity, decimal
from simulation.data import Dataset, Measurement, Source, stated, upper_limit
from simulation.datasets.pendulums import DEGREE_PER_HOUR

KILOGRAM = Quantity(1.0, Dimension(mass=1))

FOUCAULT_NOTE = Source(
    "L. Foucault, 'Démonstration physique du mouvement de rotation de la terre au moyen du "
    "pendule', Comptes rendus hebdomadaires des séances de l'Académie des sciences 32, 135-138 "
    "(1851), session of 3 February",
    where="p. 137: the cave's wire, 2 m, its brass bob, 5 kg, the first arcs, 15 to 20 degrees; "
    "p. 138: 'la trace horizontale du plan d'oscillation ne fait pas un tour entier dans les "
    "vingt-quatre heures', and the 11 m wire in the Méridienne room of the Observatoire; p. 136: "
    "the displacement of the plane equal to the Earth's angular motion in the same time "
    "multiplied by the sine of the latitude (the sine law, a theory). Read in the proofread "
    "transcription of the volume's scan (fr.wikisource.org, pages 145 to 148 of the djvu); the "
    "Internet Archive's file for the issue of 3 February answered with an error",
    url="https://fr.wikisource.org/wiki/Démonstration_physique_du_mouvement_de_rotation_de_la_Terre_au_moyen_du_pendule",
)
OBSERVATOIRE_COORDINATES = Source(
    "Wikipedia (French), 'Observatoire de Paris', the coordinates printed in the article, "
    "48° 50′ 11″ N: a secondary source, read on 2026-10-07",
    where="the coordinates box; no primary survey of the Observatoire's latitude was read",
    url="https://fr.wikipedia.org/wiki/Observatoire_de_Paris",
)

NO_TURN_IN_A_DAY = upper_limit(
    "Foucault's cave: the plane's turning, below a full turn in 24 hours",
    decimal("15", DIMENSIONLESS) * DEGREE_PER_HOUR,  # 360 degrees over 24 hours
    "",
    DEGREE_PER_HOUR.dimension,
    FOUCAULT_NOTE,
    note="The only measured statement of the rate in the note, and it bounds the rate from "
    "above: 'La grandeur moyenne de ce mouvement, rapportée au temps qu'il emploie à se "
    "produire, montre, conformément aux indications de la théorie, que sous nos latitudes la "
    "trace horizontale du plan d'oscillation ne fait pas un tour entier dans les vingt-quatre "
    "heures'. The cellar's mean rate, observed, is what bounds it; the theory it agrees with "
    "is the sine law, which has no row. "
    "The bound is 360 degrees over 24 hours, 15 degrees an hour, worked in code. The note "
    "states no confidence. The plane's trace moved to the observer's left, clockwise seen "
    "from above.",
)

FOUCAULT_1851 = Dataset(
    "FOUCAULT_1851",
    "Foucault's 1851 pendulum: its sizes, its one bound on the turning, the Observatoire's latitude",
    FOUCAULT_NOTE,
    [
        NO_TURN_IN_A_DAY,
        stated(
            "The cave pendulum's wire",
            "2",
            METRE,
            FOUCAULT_NOTE,
            note="An input, precision as printed: 'il se développe sur une longueur de 2 mètres'.",
        ),
        Measurement(
            "The cave pendulum's bob",
            decimal("5", DIMENSIONLESS) * KILOGRAM,
            None,
            FOUCAULT_NOTE,
            "An input, precision as printed: 'Cette sphère pèse 5 kilogrammes'.",
            "unknown",
        ),
        stated(
            "The Méridienne pendulum's wire",
            "11",
            METRE,
            FOUCAULT_NOTE,
            note="An input, precision as printed: 'une longueur de 11 mètres'. The note prints "
            "no mass for this bob.",
        ),
        Measurement(
            "The Observatoire's latitude, degrees north",
            decimal("48", DIMENSIONLESS)
            + decimal("50", DIMENSIONLESS) / decimal("60", DIMENSIONLESS)
            + decimal("11", DIMENSIONLESS) / decimal("3600", DIMENSIONLESS),
            None,
            OBSERVATOIRE_COORDINATES,
            "An input, printed as 48 degrees 50 minutes 11 seconds and worked in code. The "
            "Comptes rendus note prints no latitude for any of the pendulums.",
            "unknown",
        ),
    ],
    note="The note's sine law is a prediction and has no row; its measured statements are one "
    "bound and the pendulums' sizes. No rate in degrees an hour, and no latitude, is printed "
    "in it.",
)
