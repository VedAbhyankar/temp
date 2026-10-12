"""Sirius B, the nearest white dwarf: its mass and radius, as Bond et al. (2017) give them (Tier 14d's trigger).

The mass is the dynamical mass of the binary's orbit, 1.018 +/- 0.011 M_sun. The radius is derived from the
absolute flux and the spectroscopic effective temperature, 0.008098 +/- 0.000046 R_sun. Both are read from the
arXiv v1 text (arXiv:1703.10625, 30 March 2017). The published version (ApJ 840, 70) was not read.

A figure of 0.00864 +/- 0.00012 R_sun was given for the radius in the brief of this tier. It is not in the arXiv v1
text (searched for "0.00864" and "0.0086"), so it is not a record here: it stays unverified, and the comparison of
Tier 14d uses the figure the text prints.
"""

from engine.tier0_kinematics_scalar.quantity import DIMENSIONLESS
from simulation.data import Dataset, Source, measured

BOND = Source(
    "H. E. Bond, G. H. Schaefer, R. L. Gilliland, J. B. Holberg, B. D. Mason, I. W. Lindenblad, M. Seitz-McLeese, "
    "W. D. Arnett, P. Demarque, F. Spada, P. A. Young, M. A. Barstow, M. R. Burleigh, D. Gudehus, 'The Sirius System "
    "and Its Astrophysical Puzzles: Hubble Space Telescope and Ground-based Astrometry', The Astrophysical Journal "
    "840, 70 (2017), doi:10.3847/1538-4357/aa6af8",
    where="the text of arXiv:1703.10625v1: the mass in the introduction (1.018 +/- 0.011 M_sun); the radius in the "
    "passage on Sirius B's spectrum and absolute flux (0.008098 +/- 0.000046 R_sun, Teff = 25,369 +/- 46 K)",
    url="https://arxiv.org/abs/1703.10625",
)

SIRIUS_B = Dataset(
    "SIRIUS B",
    "Sirius B: the white dwarf's mass and radius",
    BOND,
    [
        measured(
            "mass",
            "1.018",
            "0.011",
            DIMENSIONLESS,
            BOND,
            note="in solar masses; the dynamical mass of the binary's orbit",
        ),
        measured(
            "radius",
            "0.008098",
            "0.000046",
            DIMENSIONLESS,
            BOND,
            note="in solar radii; from the absolute flux with Teff = 25,369 K; the internal error of the fit, "
            "without the larger systematic uncertainty the paper notes. The brief's 0.00864 +/- 0.00012 is "
            "unverified and not recorded.",
        ),
    ],
    note="Crossref (10.3847/1538-4357/aa6af8): Bond et al., ApJ 840, 70, published 2017-05-08; the figures checked "
    "against the arXiv v1 text on 2026-10-12.",
)
