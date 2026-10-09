"""Oscillations measured on real structures: the Tacoma Narrows bridge, London's Millennium
Bridge, and a falling slinky.

None of these figures is printed with an uncertainty, and none has a scatter to estimate
one from: each enters as a statement (simulation.data.stated), and every comparison with
it is undecided (A0.40). Tier 9's presets set the models' frequencies and kinds of growth
beside them.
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
INGENIA = Source(
    "'Stabilising the London Millennium Bridge', Ingenia (Royal Academy of Engineering), its "
    "authors and issue to verify, after P. Dallard, A. J. Fitzpatrick, A. Flint, "
    "S. Le Bourva, A. Low, R. M. Ridsdill Smith and M. Willford, 'The London Millennium "
    "Footbridge', The Structural Engineer 79(22) (2001)",
    where="the spans' first lateral frequencies: south 0.77 Hz, centre 0.49 Hz, north 1.05 Hz",
    url="https://ingenia.org.uk/articles/stabilising-the-london-millennium-bridge/",
)
BELYKH = Source(
    "I. Belykh et al., 'Emergence of the London Millennium Bridge instability without "
    "synchronisation', Nature Communications 12, 7223 (2021)",
    where="Dallard et al.'s damping coefficient per pedestrian, -300 N s/m, for lateral modes "
    "of 0.5 to 1 Hz",
    url="https://www.ncbi.nlm.nih.gov/pmc/articles/PMC8664840/",
)
STROGATZ = Source(
    "S. H. Strogatz, D. M. Abrams, A. McRobie, B. Eckhardt and E. Ott, 'Crowd synchrony on "
    "the Millennium Bridge', Nature 438, 43-44 (2005)",
    where="the critical crowd above which the sway grows, about 165 walkers, beside Arup's "
    "crowd tests",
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
        stated("Millennium Bridge, south span, lateral", "0.77", FREQUENCY, INGENIA),
        stated("Millennium Bridge, centre span, lateral", "0.49", FREQUENCY, INGENIA),
        stated("Millennium Bridge, north span, lateral", "1.05", FREQUENCY, INGENIA),
        stated(
            "Millennium Bridge, damping per walker",
            "300",
            PER_WALKER,
            BELYKH,
            "Dallard et al.'s empirical figure, as Belykh et al. cite it: each walker's "
            "sideways force follows the deck's velocity, a damping of -300 N s/m.",
        ),
        stated("Millennium Bridge, critical crowd", "165", DIMENSIONLESS, STROGATZ),
        stated(
            "a slinky's collapse time",
            "0.3",
            SECOND,
            CROSS,
            "'typically about 0.3 s', for the slinkies the paper filmed; their masses and "
            "stiffnesses are to read (docs/sources/TO_READ.md).",
        ),
    ],
    note="Traced by web search on 2026-10-06; every source's own page is listed in "
    "docs/sources/TO_READ.md, where the figures are to be read against the print.",
)
