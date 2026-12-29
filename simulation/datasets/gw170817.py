"""GW170817 binary neutron star inspiral and GRB 170817A arrival delay (docs/guides/data.md).

B. P. Abbott et al. (LIGO Scientific and Virgo Collaborations), 'GW170817: Observation of Gravitational
Waves from a Binary Neutron Star Inspiral', Phys. Rev. Lett. 119, 161101 (2017).
Multi-messenger time delay Delta t = 1.74 +- 0.05 s between gravitational-wave coalescence and
GRB 170817A detection (ApJL 848, L13, 2017).
"""

from mathematics.core.quantity import DIMENSIONLESS, SECOND
from simulation.epistemic.data import Dataset, Source, measured

GW170817_PRL = Source(
    "B. P. Abbott et al. (LIGO Scientific and Virgo Collaborations), 'GW170817: Observation of "
    "Gravitational Waves from a Binary Neutron Star Inspiral', Phys. Rev. Lett. 119, 161101 (2017)",
    where="Table I (low-spin prior): source-frame chirp mass 1.188 (+0.004, -0.002) M_sun, "
    "total mass 2.74 (+0.04, -0.01) M_sun (90% credible intervals, half-width / 1.6449)",
    url="https://doi.org/10.1103/PhysRevLett.119.161101",
)

GW170817_MULTIMESSENGER = Source(
    "B. P. Abbott et al. (LIGO Scientific, Virgo, Fermi-GBM, and INTEGRAL), 'Gravitational Waves and "
    "Gamma-Rays from a Binary Neutron Star Merger: GW170817 and GRB 170817A', ApJL 848, L13 (2017)",
    where="abstract: GRB 170817A arrived 1.74 +- 0.05 s after coalescence time",
    url="https://doi.org/10.3847/2041-8213/aa920c",
)

GW170817 = Dataset(
    "GW170817",
    "GW170817 binary neutron star inspiral masses and GRB 170817A multi-messenger delay",
    GW170817_PRL,
    [
        measured(
            "source-frame chirp mass in solar masses",
            "1.188",
            "0.00182",
            DIMENSIONLESS,
            GW170817_PRL,
            note="1.188 (+0.004, -0.002) M_sun (90% credible interval); symmetrised 0.003 / 1.6449.",
        ),
        measured(
            "total binary mass in solar masses",
            "2.74",
            "0.0152",
            DIMENSIONLESS,
            GW170817_PRL,
            note="2.74 (+0.04, -0.01) M_sun (90% credible interval); symmetrised 0.025 / 1.6449.",
        ),
        measured(
            "GRB 170817A delay after GW coalescence",
            "1.74",
            "0.05",
            SECOND,
            GW170817_MULTIMESSENGER,
            note="1.74 +- 0.05 s across ~40 Mpc; constrains |c_gw - c| / c to parts in 10^15.",
        ),
    ],
    note="Multi-messenger gravitational-wave benchmark complementing GW150914 and GRAVITY_SPEED.",
)
