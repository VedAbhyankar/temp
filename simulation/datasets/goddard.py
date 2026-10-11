"""Goddard's first liquid-fuelled flight, Auburn, Massachusetts, 16 March 1926: the height,
the range and the time of his diary entry.

The diary gives the three figures in feet and seconds, read by eye and by hand, with no
uncertainty and no word on how they were taken: statements, each comparison undecided
(DATA.md). The rocket's fuelled weight and its thrust are not here: the account that prints
them names no source for them, and they enter the preset as assumptions, labelled as such in its
explainer.
"""

from engine.tier0_kinematics_scalar.quantity import DIMENSIONLESS, METRE, SECOND, decimal
from simulation.data import Dataset, Measurement, Source, stated

FOOT = decimal("0.3048", METRE)  # the international foot, exact since 1959

DIARY = Source(
    "R. H. Goddard, diary, 16 March 1926, Clark University Archives and Special Collections; "
    "printed in E. C. Goddard and G. E. Pendray (eds.), The Papers of Robert H. Goddard, "
    "McGraw-Hill, 1970, vol. 2 (page TO_READ)",
    where="the entry for 16 March: 'Tried rocket at 2:30. It rose 41 feet & went 184 feet in "
    "2.5 secs., after the lower half of the nozzle burned off.' As quoted by This Day in "
    "Aviation, '16 March 1926', read 2026-10-11",
    url="https://www.thisdayinaviation.com/16-march-1926/",
)


def _feet(label, text, note=""):
    """A length printed in feet, held in metres, its sigma unknown (A0.40)."""
    return Measurement(label, decimal(text, DIMENSIONLESS) * FOOT, None, DIARY, note, "unknown")


GODDARD_1926 = Dataset(
    "GODDARD_1926",
    "Goddard's first liquid-fuelled flight, 16 March 1926: its height, range and time",
    DIARY,
    [
        _feet("Goddard 1926: the height it rose, 41 ft", "41", "printed as '41 feet'."),
        _feet("Goddard 1926: the distance it went, 184 ft", "184", "printed as '184 feet'."),
        stated("Goddard 1926: the time of the flight, 2.5 s", "2.5", SECOND, DIARY,
               "printed as '2.5 secs.'"),
    ],
    note="Figures as printed in the diary entry, quoted on 2026-10-11, none with an uncertainty: "
    "statements, every comparison undecided. The Papers' page is to be read (TO_READ).",
)
