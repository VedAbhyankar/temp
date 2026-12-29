"""Oscillations measured on real structures: the Tacoma Narrows bridge, London's Millennium
Bridge, and a falling slinky.

None of these figures is printed with an uncertainty, and none has a scatter to estimate
one from: each enters as a statement (simulation.data.stated), and every comparison with
it is undecided (A0.40). Tier 9's presets set the models' frequencies and kinds of growth
beside them. The Millennium Bridge's figures are Dallard et al.'s own, by page. A critical
crowd of about 165 walkers is untraced and is left out (docs/project/sources/TO_READ.md).
"""

from mathematics.core.quantity import DIMENSIONLESS, METRE, SECOND, Dimension
from mathematics.core.units_dynamics import KILOGRAM
from simulation.epistemic.data import Dataset, Source, stated

FREQUENCY = Dimension(time=-1)
PER_WALKER = Dimension(mass=1, time=-1)  # N s/m: a force per unit of velocity
PER_AREA = Dimension(length=-2)  # people per square metre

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
DALLARD_OPENING = Source(
    DALLARD.citation,
    where="p. 20, 'Opening day': 'a maximum of 2000 people on the deck at any one time, resulting "
    "in a maximum density of between 1.3 and 1.5 people per square metre'",
)
DALLARD_GEOMETRY = Source(
    DALLARD.citation,
    where="p. 17: 'The lengths of the three spans are 81m for the north span, 144m for the main "
    "span ... and 108m for the south span'; 'The 4m wide deck structure'",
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
            "Millennium Bridge, south span, modal mass, measured",
            "160000",
            KILOGRAM,
            DALLARD,
            "160 t, Table 3's measured modal mass for SL1 (p. 33); 181 t by analysis.",
        ),
        stated(
            "Millennium Bridge, opening day, lower density",
            "1.3",
            PER_AREA,
            DALLARD_OPENING,
            "The lower bound of the maximum density, people per square metre on the deck.",
        ),
        stated(
            "Millennium Bridge, opening day, upper density",
            "1.5",
            PER_AREA,
            DALLARD_OPENING,
            "The upper bound of the maximum density, people per square metre on the deck.",
        ),
        stated(
            "Millennium Bridge, opening day, most people on the deck at once",
            "2000",
            DIMENSIONLESS,
            DALLARD_OPENING,
            "Analysis of video footage (p. 20); the bridge's deck is then 1.5 people per m2 on "
            "average over the spans' 333 m and 4 m width.",
        ),
        stated(
            "Millennium Bridge, north span, length",
            "81",
            METRE,
            DALLARD_GEOMETRY,
            "The three spans' lengths: north 81 m, centre 144 m, south 108 m (p. 17).",
        ),
        stated(
            "Millennium Bridge, centre span, length",
            "144",
            METRE,
            DALLARD_GEOMETRY,
            "The main span between the piers, 144 m (p. 17).",
        ),
        stated(
            "Millennium Bridge, south span, length",
            "108",
            METRE,
            DALLARD_GEOMETRY,
            "The south span, 108 m (p. 17).",
        ),
        stated(
            "Millennium Bridge, deck width",
            "4",
            METRE,
            DALLARD_GEOMETRY,
            "The deck is 4 m wide between its edge tubes (p. 17).",
        ),
        stated(
            "a slinky's collapse time",
            "0.3",
            SECOND,
            CROSS,
            "'typically about 0.3 s', for the slinkies the paper filmed; their masses and "
            "stiffnesses are to read (docs/project/sources/TO_READ.md).",
        ),
    ],
    note="Traced by web search on 2026-10-06; the Millennium Bridge rows are Dallard et al.'s, "
    "read in review on 2026-10-08. The critical crowd of about 165 walkers is untraced and left "
    "out (TO_READ.md, D9.14). Every source's own page is listed in "
    "docs/project/sources/TO_READ.md, where the figures are to be read against the print.",
)
