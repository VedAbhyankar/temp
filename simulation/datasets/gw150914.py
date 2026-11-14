"""GW150914, the first binary black hole merger seen in gravitational waves: the figures Tier 15d's chirp is set against.

Every figure is as Abbott et al. print it (PRL 116, 061102, 2016), each with its standard uncertainty where the paper
gives one. A 90% credible interval (Table I) is taken as ±1.6449 standard uncertainties, a Gaussian's two-sided 90%
quantile, with the mean half-width of its two sides; the paper prints no covariance, so the inputs are independent.
Conventions: docs/guides/data.md.
"""

import math

from engine.tier0_kinematics_scalar.quantity import DIMENSIONLESS, SECOND, Quantity
from engine.tier5_gravitation.units import SIGMAS
from engine.tier15d_waves.inspiral import chirp_mass
from simulation.data import Dataset, Source, measured, stated

ABBOTT = Source(
    "B. P. Abbott et al. (LIGO Scientific and Virgo Collaborations), 'Observation of Gravitational Waves from a "
    "Binary Black Hole Merger', Physical Review Letters 116, 061102 (2016), doi:10.1103/PhysRevLett.116.061102",
    where="Table I (the source-frame masses and redshift, medians with 90% credible intervals); the paragraph after "
    "Fig. 1 (the rise from 35 to 150 Hz over 0.2 s, and M ≃ 30 M⊙ in the detector frame). Read as arXiv:1602.03837 "
    "on 2026-10-12",
    url="https://doi.org/10.1103/PhysRevLett.116.061102",
)

PRIMARY = measured(
    "source-frame mass of the primary black hole", "36", "2.736", DIMENSIONLESS, ABBOTT,
    note="Table I: 36 (+5, −4) M_⊙ in the source frame. Standard uncertainty 4.5 / 1.6449.",
)
SECONDARY = measured(
    "source-frame mass of the secondary black hole", "29", "2.432", DIMENSIONLESS, ABBOTT,
    note="Table I: 29 (+4, −4) M_⊙ in the source frame. Standard uncertainty 4.0 / 1.6449.",
)
REDSHIFT = measured(
    "source redshift z", "0.09", "0.0213", DIMENSIONLESS, ABBOTT,
    note="Table I: 0.09 (+0.03, −0.04). Standard uncertainty 0.035 / 1.6449.",
)
PRINTED_CHIRP = stated(
    "detector-frame chirp mass, as printed", "30", DIMENSIONLESS, ABBOTT,
    note="The paragraph after Fig. 1: M ≃ 30 M⊙ in the detector frame, with no interval.",
)
PRINTED_RISE = stated(
    "the rise from 35 to 150 Hz, as printed", "0.2", SECOND, ABBOTT,
    note="The paragraph after Fig. 1: over 0.2 s the signal rises from 35 to 150 Hz, with no interval.",
)

GW150914 = Dataset(
    "GW150914",
    "GW150914: the masses, redshift and rise of the first observed binary black hole merger",
    ABBOTT,
    [PRIMARY, SECONDARY, REDSHIFT, PRINTED_CHIRP, PRINTED_RISE],
)


def detector_masses():
    """The two masses in the detector frame, (1 + z) times the source frame, in solar masses (floats)."""
    z = REDSHIFT.value.value
    return (1.0 + z) * PRIMARY.value.value, (1.0 + z) * SECONDARY.value.value


def detector_chirp_mass():
    """𝓜_det = (1 + z) 𝓜(m_1, m_2), as a Quantity whose range is SIGMAS standard uncertainties.

    First-order propagation of the three measured figures in quadrature: ∂ ln𝓜/∂m = (3/5)/m − (1/5)/(m_1 + m_2)
    for each mass, and ∂ ln(1 + z)/∂z = 1/(1 + z).
    """
    m1, m2 = PRIMARY.value.value, SECONDARY.value.value
    z = REDSHIFT.value.value
    s1, s2, sz = PRIMARY.sigma.value, SECONDARY.sigma.value, REDSHIFT.sigma.value
    total = m1 + m2
    d1 = 0.6 / m1 - 0.2 / total
    d2 = 0.6 / m2 - 0.2 / total
    value = (1.0 + z) * chirp_mass(m1, m2)
    relative = math.sqrt((d1 * s1) ** 2 + (d2 * s2) ** 2 + (sz / (1.0 + z)) ** 2)
    return Quantity(value, DIMENSIONLESS, radius=SIGMAS * value * relative)
