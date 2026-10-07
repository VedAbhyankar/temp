"""Perrin's measurements of Brownian displacements, and the count of atoms he drew from them.

Every figure is copied from the page images of the English editions held by the Internet
Archive, read beside their OCR text, and checked by its sums:

- J. Perrin, "Mouvement brownien et réalité moléculaire", Annales de chimie et de physique,
  8th series, 18, 5-114 (1909), in F. Soddy's translation, Brownian Movement and Molecular
  Reality (Taylor and Francis, London, 1910): Chaudesaigues's two series (§29, pp. 60-61),
  the projections of their displacements on an axis (§31, p. 65), the 365 displacements of
  Dabrowski's mastic grains of radius 0.52 μm set from one origin (§30 and §31, Fig. 7,
  pp. 66-68).
- J. Perrin, Atoms, D. Ll. Hammick's translation of Les Atomes (Constable, London, 1916):
  the 500 displacements of grains of radius 0.367 μm, every 30 s (§73, pp. 118-119), and the
  seven series of §75 (p. 123).

A count is a tally of independent displacements: its standard uncertainty is √n, counting
statistics, the basis of each such figure. Perrin states no uncertainty for N; the seven
series measure one quantity, so their scatter gives its sigma (DATA.md, rule 2). The tables
the presets read whole are kept as tuples beside the measurements.
"""

import math

from engine.tier0_kinematics_scalar.quantity import DIMENSIONLESS, METRE
from simulation.data import Dataset, Source, measured, stated

PERRIN_1909 = Source(
    "J. Perrin, 'Mouvement brownien et réalité moléculaire', Annales de chimie et de physique "
    "(8) 18, 5-114 (1909); translated by F. Soddy as Brownian Movement and Molecular Reality "
    "(Taylor and Francis, London, 1910)",
    where="§29-31, pp. 60-68 of the translation",
    url="https://archive.org/details/brownianmovement00perr",
)
PERRIN_1916 = Source(
    "J. Perrin, Atoms, translated by D. Ll. Hammick (Constable, London, 1916)",
    where="§73 and §75, pp. 116-123",
    url="https://archive.org/details/atomsjean00perrrich",
)

MICRON = 1e-6

# Fig. 7 of 1909: 365 displacements of mastic grains of radius 0.52 μm (§30), set from one
# origin, counted in rings 2 μm wide; ρ² = 7.16² μm² their mean square (p. 67).
RINGS_1909 = {
    "edges": (0.0, 2.0, 4.0, 6.0, 8.0, 10.0, 12.0, 14.0, 16.0, math.inf),  # μm
    "observed": (24, 76, 90, 67, 45, 34, 20, 4, 5),
    "perrins calculated": (27, 71, 84, 76, 54, 30, 14, 5, 4),
    "root mean square": 7.16,  # μm, ρ
    "mean": 6.4,  # μm, ε, p. 68
    "radius": 0.52,  # μm
    "count": 365,
}

# Atoms (1916), pp. 118-119: 500 displacements of grains of radius 0.367 μm in 30 s, rings
# e/4 wide, e = 7.84 μm the root mean square. The found column sums to 501 within 9e/4.
RINGS_1916 = {
    "rings": 9,  # ring k from k e/4 to (k + 1) e/4
    "observed": (34, 78, 106, 103, 75, 49, 30, 17, 9),
    "perrins calculated": (32, 83, 107, 105, 75, 50, 27, 14, 7),
    "perrins shares": (0.063, 0.167, 0.214, 0.210, 0.150, 0.100, 0.054, 0.028, 0.014),
    "root mean square": 7.84,  # μm, e
    "radius": 0.367,  # μm
    "interval": 30.0,  # s
    "count": 500,
}

# 1909, p. 65: Chaudesaigues's displacements in 30 s of gamboge grains of radius 0.212 μm,
# projected on an arbitrary horizontal axis, counted by the size of the projection in bins
# of 1.7 μm (5 mm of his squared paper). ξ² the mean square projection at 30 s (pp. 60-61).
PROJECTIONS_1909 = {
    "edges": (0.0, 1.7, 3.4, 5.1, 6.8, 8.5, 10.2, 11.9, 13.6, 15.3, 17.0),  # μm
    "first": {
        "observed": (38, 44, 33, 33, 35, 11, 14, 6, 5, 2),
        "perrins calculated": (48, 43, 40, 30, 23, 16, 11, 6, 4, 2),
        "mean square": 50.2,  # μm², ξ² at 30 s, p. 60
        "viscosity": 0.011,  # poise, water at 17 °C
    },
    "second": {
        "observed": (48, 38, 36, 29, 16, 15, 8, 7, 4, 4),
        "perrins calculated": (44, 40, 35, 28, 21, 15, 10, 5, 4, 2),
        "mean square": 45.0,  # μm², p. 61
        "viscosity": 0.012,  # poise
    },
    "radius": 0.212,  # μm
    "interval": 30.0,  # s
}

# Chaudesaigues's two series (1909, pp. 60-61): the time, the mean square projection ξ² in
# units of 10⁻⁸ cm² (μm²), and the N he drew from it, in 10²²; at 90 s in the first series
# a digit of ξ² is lost in the print ("1 8"), left out.
CHAUDESAIGUES_SERIES = {
    "first": ((30, 50.2, 66), (60, 113.5, 59), (90, None, 78), (120, 144.0, 89)),
    "second": ((30, 45.0, 68), (60, 86.5, 70.5), (90, 140.0, 71), (120, 195.0, 62)),
    "temperature": 290.15,  # K, water at 17 °C, the first series
}

# Atoms (1916), §75, p. 123: 100 ξ (ξ the viscosity in poise), the emulsion, the radius in
# μm, the mass in 10⁻¹⁵ g, the displacements recorded, and N in 10²².
SERIES_1916 = (
    ("I", "gamboge", "1", 0.50, 600, 100, 80.0),
    ("II", "gamboge", "1", 0.212, 48, 900, 69.5),
    ("III", "the same grains in sugar solution (35 per cent)", "4 to 5", 0.212, 48, 400, 55.0),
    ("IV", "mastic", "1", 0.52, 650, 1000, 72.5),
    ("V", "very large mastic grains in urea solution (27 per cent)", "1.2", 5.50, 750_000, 100,
     78.0),  # fmt: skip
    ("VI", "gamboge in glycerine (1/10 water)", "125", 0.385, 290, 100, 64.0),
    ("VII", "gamboge grains of very uniform equality", "1", 0.367, 246, 1500, 68.8),
)


def _series_mean():
    """The seven series' N: their mean and the standard error of that mean, from their
    scatter (DATA.md, rule 2), as decimal texts in units of 10²² a mole."""
    values = [row[-1] for row in SERIES_1916]
    mean = math.fsum(values) / len(values)
    spread = math.sqrt(math.fsum((v - mean) ** 2 for v in values) / (len(values) - 1))
    return f"{mean:.4f}e22", f"{spread / math.sqrt(len(values)):.4f}e22"


def _ring_counts(label, table, source):
    return [
        measured(f"{label}, ring {k + 1}", str(n), f"{math.sqrt(n):.4g}", DIMENSIONLESS, source,
                 note="sigma = sqrt(n), counting statistics")  # fmt: skip
        for k, n in enumerate(table["observed"])
    ]


def _estimated(measurement, basis):
    """A measurement whose sigma the source does not print, labelled with where it comes from
    (DATA.md, A0.40)."""
    measurement.basis = basis
    return measurement


_MEAN, _ERROR = _series_mean()

BROWNIAN = Dataset(
    "BROWNIAN",
    "Perrin's Brownian displacements and his count of atoms",
    PERRIN_1909,
    [
        *_ring_counts("365 displacements of 0.52 um mastic", RINGS_1909, PERRIN_1909),
        *_ring_counts("500 displacements of 0.367 um gamboge", RINGS_1916, PERRIN_1916),
        measured(
            "mean over root mean square, 365 displacements",
            "0.8939",
            "0.0071",
            DIMENSIONLESS,
            PERRIN_1909,
            note="6.4 um / 7.16 um (pp. 67-68); sigma the spread of the ratio of 365 "
            "displacements, 0.152/sqrt(365) of 0.886 (brownian.ratio_error). Atoms (p. 119) "
            "prints the found and the predicted the other way round, .886 against .894.",
        ),
        _estimated(
            measured(
                "Avogadro's number, the mean of Perrin's seven series",
                _MEAN,
                _ERROR,
                DIMENSIONLESS,
                PERRIN_1916,
                note="the seven N of §75 (p. 123), 55 to 80 x 10^22; sigma the standard error of "
                "their mean, from their scatter; the unit per mole left implicit",
            ),
            "scatter of the seven series",
        ),
        _estimated(
            measured(
                "Avogadro's number, series VII",
                "68.8e22",
                "1.8e22",
                DIMENSIONLESS,
                PERRIN_1916,
                note="1500 displacements of 0.367 um grains; sigma the floor counting alone "
                "sets, N/sqrt(1500), the radius's own error not included; N sqrt(2/1500) = "
                "2.5e22 were the displacements projections on one axis",
            ),
            "counting floor, estimated",
        ),
        measured(
            "mean square projection in 30 s, Chaudesaigues's first series",
            "50.2e-12",
            "4.8e-12",
            METRE**2,
            PERRIN_1909,
            note="xi^2 = 50.2 x 10^-8 cm^2 (p. 60), gamboge grains of radius 0.212 um in water "
            "at 17 C, viscosity 0.011 poise; sigma = xi^2 sqrt(2/221), the spread of a mean "
            "square of 221 Gaussian projections, the count of p. 65's table",
        ),
        measured(
            "mean square projection in 30 s, Chaudesaigues's second series",
            "45.0e-12",
            "4.4e-12",
            METRE**2,
            PERRIN_1909,
            note="xi^2 = 45 x 10^-8 cm^2 (p. 61), the same grains, viscosity 0.012 poise, the "
            "temperature not printed; sigma = xi^2 sqrt(2/205), p. 65's count",
        ),
        stated("root mean square displacement, 1909 Fig. 7", "7.16e-6", METRE, PERRIN_1909),
        stated("root mean square displacement, Atoms Fig. 10", "7.84e-6", METRE, PERRIN_1916),
    ],
    note="Counts read from the page images and checked by their sums: 365 in 1909's rings, "
    "221 and 205 in Chaudesaigues's projections, 501 within 9e/4 in Atoms's rings, where the "
    "text says 500.",
)
