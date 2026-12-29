"""Romer's eclipses of Io, as the Royal Society printed the Journal des scavans's report in
English in 1677: the data Tier 5's Romer preset sets beside the light time the Earth's and
Jupiter's motion gives (docs/project/plans/archive/scenarios.md).

Read on 2026-10-07 from the Internet Archive's copy of JSTOR's Early Journal Content scan,
pp. 893-894. The report gives light "twenty two" for the whole diameter of the Earth's orbit,
no unit printed: minutes by the figure of "3 1/2 minutes" for 210 diameters of the Earth
beside it, and minutes as Huygens read it (Traite de la lumiere, 1690, chapter I, "about 22
minutes of time"). The report is anonymous; who found the delay, Romer, Cassini or the
Observatory together, is disputed (Bobis and Lequeux 2008; Fabricius 2019). It gives the
emersion of Io on 9 November 1676 seen at Paris "at 5 a Clock, 35'. 45''. at Night, 10 minutes
later than it was to be expected, by deducing it from those that had been observed in the
Month of August". It prints no uncertainty, and names no day in August: every comparison with
these figures is undecided (A0.40). Conventions: docs/guides/data.md.
"""

from mathematics.core.quantity import SECOND, decimal
from simulation.epistemic.data import Dataset, Measurement, Source

MINUTE = decimal("60", SECOND)

ROEMER_1677 = Source(
    "'A Demonstration concerning the Motion of Light, communicated from Paris, in the Journal "
    "des Scavans, and here made English', Philosophical Transactions 12, 893-894 (1677)",
    where="p. 894: 'in proportion of twenty two for the whole interval of H E, which is the "
    "double of the interval that is from hence to the Sun', and the emersion of the first "
    "satellite 'observed at Paris the 9th of November last at 5 a Clock, 35'. 45''. at Night, "
    "10 minutes later than it was to be expected, by deducing it from those that had been "
    "observed in the Month of August, when the Earth was much nearer to Jupiter'; p. 893: one "
    "revolution of the satellite in 'about 42 1/2 hours'. Read from the Internet Archive's copy "
    "of JSTOR's scan",
    url="https://archive.org/details/jstor-101779",
)


def _minutes(label, minutes, note):
    value = decimal(minutes, SECOND) / decimal("1", SECOND) * MINUTE
    return Measurement(label, value, None, ROEMER_1677, note=note, basis="unknown")


ROEMER = Dataset(
    "ROEMER",
    "Romer's delay of Io's eclipses, 1676, as the Philosophical Transactions printed it",
    ROEMER_1677,
    [
        _minutes(
            "Romer 1676: the emersion of 9 November late by",
            "10",
            "'10 minutes later than it was to be expected', from August's emersions; in "
            "minutes as printed, converted here",
        ),
        _minutes(
            "Romer 1676: light across the Earth's orbit",
            "22",
            "'twenty two for the whole interval of H E', twice the Sun's distance; in minutes, "
            "converted here",
        ),
    ],
    note="Statements with no uncertainty: history, every comparison with them undecided.",
)
