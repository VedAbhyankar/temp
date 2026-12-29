"""The expansion's measured figures, Tier 18a: Planck 2018's Table 2 and SH0ES's baseline, each as its source prints it.

Read on 2026-10-12: Planck 2018's abstract and its Table 2 (column TT,TE,EE+lowE+lensing) in the arXiv text,
arXiv:1807.06209; SH0ES's baseline in the arXiv text, arXiv:2112.04510 (its Cepheid-supernova sample gives
H0 = 73.04 +- 1.04 km/s/Mpc). The age is Table 2's row in the same column, 13.797 +- 0.023 Gyr, read against
the table's header on 2026-10-17 (the gate review); the often-quoted 13.787 +- 0.020 is the next column,
TT,TE,EE+lowE+lensing+BAO, whose H0 and Omega_m (67.66, 0.3111) are not the record's.

The Hubble constant is printed in km s^-1 Mpc^-1 and converted here with the exact megaparsec of
physics/cosmology/expansion/units.py; the age is printed in gigayears and converted with the Julian year.
Each uncertainty is a standard uncertainty, one standard deviation (A0.40).
"""

from mathematics.core.quantity import DIMENSIONLESS, METRE, SECOND, decimal
from physics.cosmology.expansion.units import MEGAPARSEC_M
from simulation.epistemic.data import Dataset, Measurement, Source, measured

PLANCK_2018 = Source(
    "Planck Collaboration (N. Aghanim et al.), 'Planck 2018 results. VI. Cosmological parameters', "
    "Astronomy & Astrophysics 641, A6 (2020), DOI 10.1051/0004-6361/201833910; arXiv:1807.06209",
    where="the abstract (H0 = (67.4 +- 0.5) km/s/Mpc, Omega_m = 0.315 +- 0.007) and Table 2, column "
    "TT,TE,EE+lowE+lensing: H0 = 67.36 +- 0.54, Omega_m = 0.3153 +- 0.0073, age 13.797 +- 0.023 Gyr",
    url="https://arxiv.org/abs/1807.06209",
)
SHOES_2022 = Source(
    "A. G. Riess et al., 'A Comprehensive Measurement of the Local Value of the Hubble Constant with "
    "1 km/s/Mpc Uncertainty from the Hubble Space Telescope and the SH0ES Team', The Astrophysical "
    "Journal Letters 934, L7 (2022), DOI 10.3847/2041-8213/ac5c5b; arXiv:2112.04510",
    where="the baseline result of the Cepheid-supernova sample: H0 = 73.04 +- 1.04 km/s/Mpc (its text)",
    url="https://arxiv.org/abs/2112.04510",
)

# The conversions, read in code: one (km/s)/Mpc in 1/s, and one gigayear in seconds (the Julian year, 365.25 d).
KM_PER_S_PER_MPC = decimal("1000", METRE / SECOND) / decimal(f"{MEGAPARSEC_M:.16e}", METRE)
GIGAYEAR = decimal("1e9", DIMENSIONLESS) * decimal("3.15576e7", SECOND)


def _hubble(label, value, sigma, source, note=""):
    """A Hubble constant printed in km/s/Mpc, held in 1/s: the printed decimal times the conversion (A0.10)."""
    v = decimal(value, DIMENSIONLESS) * KM_PER_S_PER_MPC
    s = decimal(sigma, DIMENSIONLESS) * KM_PER_S_PER_MPC
    return Measurement(label, v, s, source, note=note)


PLANCK_H0 = _hubble(
    "Planck 2018 H0", "67.36", "0.54", PLANCK_2018,
    note="Table 2, TT,TE,EE+lowE+lensing; the abstract gives 67.4 +- 0.5.",
)
PLANCK_OMEGA_M = measured("Planck 2018 Omega_m", "0.3153", "0.0073", DIMENSIONLESS, PLANCK_2018,
                          note="Table 2, TT,TE,EE+lowE+lensing; the abstract gives 0.315 +- 0.007.")
PLANCK_AGE = Measurement(
    "Planck 2018 age t0",
    decimal("13.797", DIMENSIONLESS) * GIGAYEAR,
    decimal("0.023", DIMENSIONLESS) * GIGAYEAR,
    PLANCK_2018,
    note="Table 2, the age row, column TT,TE,EE+lowE+lensing (read against the header, 2026-10-17); the +BAO column prints 13.787 +- 0.020.",
)
PLANCK_OMEGA_B_H2 = measured(
    "Planck 2018 Omega_b h^2", "0.0224", "0.0001", DIMENSIONLESS, PLANCK_2018,
    note="The abstract: Omega_b h^2 = 0.0224 +- 0.0001 from a combined analysis (read in the arXiv abstract on "
    "2026-10-19); least count 1e-4 as printed. It is the combined analysis rounded to its printed digit; the Table 2 "
    "column read for z_* prints its own value, to read there, and the abstract's sigma is itself rounded.",
)
PLANCK_Z_STAR = measured(
    "Planck 2018 z_*", "1089.92", "0.25", DIMENSIONLESS, PLANCK_2018,
    note="Table 2, column TT,TE,EE+lowE+lensing, the row z_*: 1089.92 +- 0.25, read in the arXiv HTML of 1807.06209 "
    "(arxiv.org/html/1807.06209v4, Section 3, 2026-10-19); least count 0.01 as printed.",
)
SHOES_H0 = _hubble("SH0ES 2022 H0", "73.04", "1.04", SHOES_2022,
                   note="The baseline of the Cepheid-supernova sample, its text.")

PLANCK_DATASET = Dataset(
    "PLANCK_2018",
    "Planck 2018, the base LambdaCDM fit: the Hubble constant, the matter density and the age",
    PLANCK_2018,
    [PLANCK_H0, PLANCK_OMEGA_M, PLANCK_AGE, PLANCK_OMEGA_B_H2, PLANCK_Z_STAR],
    note="The three figures of Table 2, column TT,TE,EE+lowE+lensing, as the source prints them.",
)
VALCIN_2020 = Source(
    "D. Valcin, J. L. Bernal, R. Jimenez, L. Verde and B. D. Wandelt, 'Inferring the Age of the Universe with "
    "Globular Clusters', JCAP 12 (2020) 002, DOI 10.1088/1475-7516/2020/12/002; arXiv:2007.06594",
    where="the abstract (read in the arXiv record on 2026-10-12): the oldest globular clusters' mean age "
    "t_GC = 13.32 +- 0.1 (stat.) +- 0.5 (sys.) Gyr, and the age of the universe with the clusters' formation time "
    "added, t_U = 13.5 +0.16 -0.14 (stat.) +- 0.5 (sys.) Gyr, 68% confidence, largely independent of the "
    "cosmological parameters",
    url="https://arxiv.org/abs/2007.06594",
)
# The asymmetric statistical error (+0.16, -0.14) is taken as its mean, 0.15, and added in quadrature to the
# systematic 0.5: sqrt(0.15^2 + 0.5^2) = 0.522 Gyr, one standard uncertainty (A0.40).
GLOBULAR_CLUSTER_AGE = Measurement(
    "The age of the universe from the oldest globular clusters, t_U",
    decimal("13.5", DIMENSIONLESS) * GIGAYEAR,
    decimal("0.522", DIMENSIONLESS) * GIGAYEAR,
    VALCIN_2020,
    note="The abstract's 13.5 +0.16 -0.14 (stat.) +- 0.5 (sys.) Gyr; the statistical error symmetrised to 0.15 "
    "and added in quadrature to the systematic.",
)
GLOBULAR_CLUSTER_DATASET = Dataset(
    "GLOBULAR_CLUSTERS_2020",
    "Valcin et al. 2020, the age of the universe from the oldest globular clusters, without a cosmological model",
    VALCIN_2020,
    [GLOBULAR_CLUSTER_AGE],
)
SHOES_DATASET = Dataset(
    "SHOES_2022",
    "SH0ES 2022, the local Hubble constant from Cepheids and type Ia supernovae",
    SHOES_2022,
    [SHOES_H0],
)
