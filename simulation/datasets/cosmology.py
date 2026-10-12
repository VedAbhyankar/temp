"""The expansion's measured figures, Tier 18a: Planck 2018's Table 2 and SH0ES's baseline, each as its source prints it.

Read on 2026-10-12: Planck 2018's abstract and its Table 2 (column TT,TE,EE+lowE+lensing) in the arXiv text,
arXiv:1807.06209; SH0ES's baseline in the arXiv text, arXiv:2112.04510 (its Cepheid-supernova sample gives
H0 = 73.04 +- 1.04 km/s/Mpc). The age in Planck's Table 2 is printed as 13.787 +- 0.020 Gyr; the column of that
row was not checked against the table's header (DATA.md, Cosmology).

The Hubble constant is printed in km s^-1 Mpc^-1 and converted here with the exact megaparsec of
engine/tier18a_cosmology/units.py; the age is printed in gigayears and converted with the Julian year.
Each uncertainty is a standard uncertainty, one standard deviation (A0.40).
"""

from engine.tier0_kinematics_scalar.quantity import DIMENSIONLESS, METRE, SECOND, decimal
from engine.tier18a_cosmology.units import MEGAPARSEC_M
from simulation.data import Dataset, Measurement, Source, measured

PLANCK_2018 = Source(
    "Planck Collaboration (N. Aghanim et al.), 'Planck 2018 results. VI. Cosmological parameters', "
    "Astronomy & Astrophysics 641, A6 (2020), DOI 10.1051/0004-6361/201833910; arXiv:1807.06209",
    where="the abstract (H0 = (67.4 +- 0.5) km/s/Mpc, Omega_m = 0.315 +- 0.007) and Table 2, column "
    "TT,TE,EE+lowE+lensing: H0 = 67.36 +- 0.54, Omega_m = 0.3153 +- 0.0073, age 13.787 +- 0.020 Gyr",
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
    decimal("13.787", DIMENSIONLESS) * GIGAYEAR,
    decimal("0.020", DIMENSIONLESS) * GIGAYEAR,
    PLANCK_2018,
    note="Table 2, the age row; its column is not checked against the header (DATA.md).",
)
SHOES_H0 = _hubble("SH0ES 2022 H0", "73.04", "1.04", SHOES_2022,
                   note="The baseline of the Cepheid-supernova sample, its text.")

PLANCK_DATASET = Dataset(
    "PLANCK_2018",
    "Planck 2018, the base LambdaCDM fit: the Hubble constant, the matter density and the age",
    PLANCK_2018,
    [PLANCK_H0, PLANCK_OMEGA_M, PLANCK_AGE],
    note="The three figures of Table 2, column TT,TE,EE+lowE+lensing, as the source prints them.",
)
SHOES_DATASET = Dataset(
    "SHOES_2022",
    "SH0ES 2022, the local Hubble constant from Cepheids and type Ia supernovae",
    SHOES_2022,
    [SHOES_H0],
)
