"""Oscillations measured on real structures: the Tacoma Narrows bridge, London's Millennium
Bridge, and a falling slinky.

None of these figures is printed with an uncertainty, and none has a scatter to estimate
one from: each enters as a statement (simulation.data.stated), and every comparison with
it is undecided (A0.40). Tier 9's presets set the models' frequencies and kinds of growth
beside them. The Millennium Bridge's figures are Dallard et al.'s own, by page; the
critical crowd of 165 is untraced and enters no comparison.
"""

from engine.tier0_kinematics_scalar.quantity import DIMENSIONLESS, SECOND, Dimension
from simulation.data import Dataset, Source, stated

FREQUENCY = Dimension(time=-1)
PER_WALKER = Dimension(mass=1, time=-1)  # N s/m: a force per unit of velocity

FARQUHARSON = Source(
    "F. B. Farquharson (1949), his stopwatch timing of the last oscillations of 7 November "
    "1940, as cited by D. W. Olson, S. F. Wolf and J. M. Hook, 'The Tacoma Narrows Bridge "
    "collapse', Physics Today 68(11), 64-65 (2015)",
    where="the twisting motion before the fall: 12 cycles a minute, a period of five seconds",
    url="https://physicstoday.aip.org/article/68/11/64/414979",
)
DALLARD = Source(
    "P. Dallard, A. J. Fitzpatrick, A. Flint, S. Le Bourva, A. Low, R. M. Ridsdill Smith and "
    "M. Willford, 'The London Millennium Footbridge', The Structural Engineer 79(22), 17-33 "
    "(2001)",
    where="Table 3, p. 33: the lateral modes as measured, 0.48 Hz (centre span, CL1), 0.80 Hz "
    "(south, SL1) and 1.03 Hz (north, NL1)",
)
DALLARD_DAMPING = Source(
    DALLARD.citation,
    where="p. 21: the damping 'measured at around 0.6 to 0.8% of critical'; the design had "
    "assumed 0.5%, which the paper calls conservative",
)
DALLARD_FORCE = Source(
    DALLARD.citation,
    where="p. 27: the lateral force coefficient k, 'approximately 300 Ns/m over the frequency "
    "range 0.5 to 1.0 Hz'; the critical number N_L = 8 pi f M zeta / k is on pp. 27-28",
)
UNTRACED = Source(
    "no source found: the figure of about 165 walkers is in none of P. Dallard et al. (2001), "
    "S. H. Strogatz et al., Nature 438, 43-44 (2005) with its Supplementary Information, or "
    "I. Belykh et al., Nature Communications 12, 7223 (2021), as read on 2026-10-08",
    where="untraced; listed in docs/sources/TO_READ.md. Set against no prediction",
)
CROSS = Source(
    "R. C. Cross and M. S. Wheatland, 'Modeling a falling slinky', Am. J. Phys. 80(12), "
    "1051-1060 (2012)",
    where="abstract: the collapse time is typically about 0.3 s",
    url="https://arxiv.org/abs/1208.4629",
)

OSCILLATORS = Dataset(
    "OSCILLATORS",
    "The Tacoma Narrows bridge, the Millennium Bridge and a falling slinky",
    FARQUHARSON,
    [
        stated(
            "Tacoma Narrows, the twist's frequency",
            "0.2",
            FREQUENCY,
            FARQUHARSON,
            "12 cycles a minute, as Farquharson timed them by stopwatch; converted here, "
            "12 / 60 s = 0.2 Hz. Olson et al. found the film's 16 frames a second from it.",
        ),
        stated("Millennium Bridge, south span, lateral", "0.80", FREQUENCY, DALLARD),
        stated("Millennium Bridge, centre span, lateral", "0.48", FREQUENCY, DALLARD),
        stated("Millennium Bridge, north span, lateral", "1.03", FREQUENCY, DALLARD),
        stated(
            "Millennium Bridge, damping ratio measured, low end",
            "0.006",
            DIMENSIONLESS,
            DALLARD_DAMPING,
            "0.6% of critical damping, the low end of Dallard et al.'s 'around 0.6 to 0.8%'.",
        ),
        stated(
            "Millennium Bridge, damping ratio measured, high end",
            "0.008",
            DIMENSIONLESS,
            DALLARD_DAMPING,
            "0.8% of critical damping, the high end of the same range.",
        ),
        stated(
            "Millennium Bridge, damping ratio assumed in design",
            "0.005",
            DIMENSIONLESS,
            DALLARD_DAMPING,
            "0.5% of critical damping: the design's assumption (no measurement).",
        ),
        stated(
            "Millennium Bridge, damping per walker",
            "300",
            PER_WALKER,
            DALLARD_FORCE,
            "Dallard et al.'s empirical figure (Belykh et al. 2021 cite it): each walker's "
            "sideways force follows the deck's velocity, a damping of -300 N s/m at the "
            "antinode.",
        ),
        stated(
            "Millennium Bridge, critical crowd (untraced)",
            "165",
            DIMENSIONLESS,
            UNTRACED,
            "Held only to record the gap; no comparison uses it. Dallard's critical number is "
            "N_L = 8 pi f M zeta / k, for walkers spread over a sinusoidal mode (pp. 27-28).",
        ),
        stated(
            "a slinky's collapse time",
            "0.3",
            SECOND,
            CROSS,
            "'typically about 0.3 s', for the slinkies the paper filmed; their masses and "
            "stiffnesses are to read (docs/sources/TO_READ.md).",
        ),
    ],
    note="Traced by web search on 2026-10-06; the Millennium Bridge rows are Dallard et al.'s, "
    "read in review on 2026-10-08; every source's own page is listed in "
    "docs/sources/TO_READ.md, where the figures are to be read against the print.",
)
