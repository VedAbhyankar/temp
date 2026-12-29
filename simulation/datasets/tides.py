"""The tides measured: NOAA's tide gauges in the open Pacific and at the mouth of the Bay of
Fundy, and Newton's figures from Sturmy's tides at Bristol (Principia III, Props. 36-37).

NOAA prints its datums and harmonic constants without an uncertainty, and Newton's figures
are deductions printed as exact; each is a statement, its sigma unknown, so each comparison
is undecided (DATA.md) and the lesson reads the size of the gap. Figures are copied as
printed and converted in code. The files: simulation/datasets/files/noaa_tides/ (retrieved
2026-10-07 from the CO-OPS Metadata API) and files/principia_book3_props36_37_motte1846.txt.
"""

from mathematics.core.quantity import DIMENSIONLESS, METRE, decimal
from simulation.epistemic.data import Dataset, Measurement, Source, stated

_API = "https://api.tidesandcurrents.noaa.gov/mdapi/prod/webapi/stations/"


def _noaa(station, name):
    return Source(
        f"NOAA Center for Operational Oceanographic Products and Services (CO-OPS), station "
        f"{station} ({name}): tidal datums, epoch 1983-2001, and harmonic constituents, "
        "metric; retrieved 2026-10-07",
        where=f"files/noaa_tides/{station}_datums.json (MN, the mean range of tide), "
        f"{station}_harcon.json (M2 and S2 amplitudes, vector averages of five years) and "
        f"{station}_station.json (the latitude, in degrees)",
        url=f"{_API}{station}/datums.json?units=metric",
    )


HONOLULU = _noaa("1612340", "Honolulu, Hawaii")
MIDWAY = _noaa("1619910", "Sand Island, Midway Islands")
EASTPORT = _noaa("8410140", "Eastport, Maine, at the mouth of the Bay of Fundy")

# Each gauge's latitude in degrees north, as its station file prints it: an input to the
# equilibrium range at that latitude, tides.local_range (A5.42).
LATITUDES = {
    "Honolulu": decimal("21.303333", DIMENSIONLESS),
    "Midway": decimal("28.211666", DIMENSIONLESS),
    "Eastport": decimal("44.90461", DIMENSIONLESS),
}

PRINCIPIA = Source(
    "I. Newton, The Mathematical Principles of Natural Philosophy, tr. A. Motte (1729), "
    "first American edition, ed. N. W. Chittenden (New York: Daniel Adee, 1846), Book III, "
    "Prop. XXXVI, Prob. XVII and Prop. XXXVII, Prob. XVIII, pp. 449-452",
    where="files/principia_book3_props36_37_motte1846.txt, from the Internet Archive's text "
    "of the scan, item newtonspmathema00newtrich",
    url="https://archive.org/details/newtonspmathema00newtrich",
)


def _ratio(label, top, bottom, source, note):
    """A ratio of two printed amplitudes, worked in code; sigma unknown (A0.40)."""
    value = decimal(top, DIMENSIONLESS) / decimal(bottom, DIMENSIONLESS)
    return Measurement(label, value, None, source, note, "unknown")


TIDES = Dataset(
    "TIDES",
    "The tides: open-Pacific and Bay of Fundy gauges, and Newton's Bristol figures",
    HONOLULU,
    [
        stated("Honolulu: mean range of tide", "0.389", METRE, HONOLULU,
               note="MN, mean high water less mean low water, 1983-2001."),
        stated("Midway: mean range of tide", "0.263", METRE, MIDWAY,
               note="MN, mean high water less mean low water, 1983-2001."),
        stated("Eastport: mean range of tide", "5.593", METRE, EASTPORT,
               note="MN, mean high water less mean low water, 1983-2001."),
        _ratio("Honolulu: S2 over M2 amplitude", "0.056", "0.171", HONOLULU,
               "S2 0.056 m over M2 0.171 m, vector averages of 2014-2018."),
        _ratio("Midway: S2 over M2 amplitude", "0.021", "0.119", MIDWAY,
               "S2 0.021 m over M2 0.119 m, vector averages of 2014-2018."),
        _ratio("Eastport: S2 over M2 amplitude", "0.415", "2.648", EASTPORT,
               "S2 0.415 m over M2 2.648 m, vector averages of 2015-2019."),
        stated("Newton: the Moon's force to the Sun's", "4.4815", DIMENSIONLESS, PRINCIPIA,
               note="Prop. XXXVII: 'S to L as 1 to 4,4815', deduced from Sturmy's 45 and 25 "
               "feet, corrected for the Moon's declination, distance and the tide's lag."),
        stated("Newton: gravity to the Sun's force", "12868200", DIMENSIONLESS, PRINCIPIA,
               note="Prop. XXXVI: the Sun's force to raise and depress the sea, summed, 'to "
               "the force of gravity as 1 to 12868200'."),
        stated("Newton: gravity to the Moon's force", "2871400", DIMENSIONLESS, PRINCIPIA,
               note="Prop. XXXVII: 'the moon's force will be to the force of gravity as 1 to "
               "2871400'."),
        _ratio("Sturmy at the Avon: spring over neap", "45", "25", PRINCIPIA,
               "Prop. XXXVII: the ascent of the water 'about 45 feet' at the syzygies, '25 "
               "only' at the quadratures, three miles below Bristol (Samuel Sturmy)."),
    ],
    note="Burntcoat Head's ranges in the Minas Basin (14.5 m to 16.3 m in secondary sources) "
    "are untraced and left out: docs/project/sources/TO_READ.md.",
)
