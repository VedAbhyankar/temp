"""YBC 7289, the Old Babylonian round tablet in the Yale Babylonian Collection: a square drawn with
its diagonals, 30 written along one side, 1;24,51,10 along the diagonal and 42;25,35 below it.

1;24,51,10 is 1 + 24/60 + 51/60^2 + 10/60^3 = 1.41421296..., the diagonal of a square of side 1;
30 times it is 42;25,35, the diagonal of the side 30 (the scribe wrote no sexagesimal point, so 30
may also be 0;30, a half, and 42;25,35 then 0;42,25,35, the half-diagonal; the multiplication is
the same). The readings are taken as the CDLI transliteration prints them, place by place. Each
figure's least count is one unit in its last sexagesimal place, 60^-3 for 1;24,51,10 and 60^-2 for
42;25,35: half of it is the bound of the written digits, sigma = (u/2)/sqrt 3 (A0.40, data.md).
"""

from mathematics.core.quantity import DIMENSIONLESS, decimal, sqrt
from simulation.epistemic.data import Dataset, Measurement, Source

CDLI_P255048 = Source(
    "Cuneiform Digital Library Initiative, artifact P255048, 'MCT 042 YBC 07289', Old Babylonian "
    "(ca. 1900-1600 BC), provenience uncertain, Yale Babylonian Collection; its transliteration "
    "(ATF) and photographs, read 2026-12-01. Primary publication as CDLI lists it: O. Neugebauer and "
    "A. Sachs, Mathematical Cuneiform Texts, American Oriental Series 29, New Haven (1945), CDLI's "
    "'MCT 042' (cited elsewhere as text Tc), unread; D. Fowler and E. Robson, 'Square root "
    "approximations in Old Babylonian mathematics: YBC 7289 in context', Historia Mathematica 25, 366-378 (1998), unread",
    where="obverse, '1.a. 30', '1.b.1. 1.24.51.10', '1.b.2. 42.25.35'; CDLI's comments: 'Babylonian "
    "square root of 2 = 1.41421296 vs. mod. 1.41421356', '1.24.51.10 /2 = 42.25.35'; reverse "
    "'(possibly erased exercise with right triangle)'",
    url="https://cdli.earth/artifacts/255048",
)


def sexagesimal(*places):
    """A sexagesimal number read place by place, the first the units: sum of d_k / 60^k, worked in
    exact decimal ranges (1;24,51,10 is sexagesimal("1", "24", "51", "10"))."""
    sixty = decimal("60", DIMENSIONLESS)
    value = decimal(places[0], DIMENSIONLESS)
    scale = decimal("1", DIMENSIONLESS)
    for digit in places[1:]:
        scale = scale / sixty
        value = value + decimal(digit, DIMENSIONLESS) * scale
    return value


def _tablet(label, places, note):
    """A figure as the tablet writes it, sigma half its last place's unit as a maximum, over sqrt 3."""
    value = sexagesimal(*places)
    unit = decimal("1", DIMENSIONLESS) / decimal("60", DIMENSIONLESS) ** (len(places) - 1)
    sigma = unit * decimal("0.5", DIMENSIONLESS) / sqrt(decimal("3", DIMENSIONLESS))
    return Measurement(label, value, sigma, CDLI_P255048, note, "maximum")


YBC_7289 = Dataset(
    "YBC_7289",
    "YBC 7289: the diagonal of a square, the Old Babylonian tablet's 1;24,51,10 and 42;25,35",
    CDLI_P255048,
    [
        _tablet("YBC 7289: the diagonal of the unit square, 1;24,51,10", ("1", "24", "51", "10"),
                "written along the diagonal; least count 60^-3"),
        _tablet("YBC 7289: the diagonal of the square of side 30, 42;25,35", ("42", "25", "35"),
                "written below the diagonal; least count 60^-2"),
    ],
    note="Read from CDLI's transliteration; the printed editions (Neugebauer and Sachs 1945, Fowler "
    "and Robson 1998) were not reached: ScienceDirect refused the fetch, and the one other copy "
    "found sat on a server whose certificate did not match.",
)
