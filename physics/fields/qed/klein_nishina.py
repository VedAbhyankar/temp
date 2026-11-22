"""The Klein-Nishina cross-section for a photon on a free electron (Tier 17b).

With k = E / m_e c^2, sigma / r_e^2 = 2 pi [ (1+k)/k^2 B(k) + ln(1+2k)/(2k) - (1+3k)/(1+2k)^2 ],
where B(k) = 2(1+k)/(1+2k) - ln(1+2k)/k (Klein and Nishina 1929, Z. Phys. 52, 853). Its
low-energy limit is the Thomson value 8 pi r_e^2 / 3, and sigma / sigma_T = 1 - 2k + (26/5) k^2.

B(k) is a difference of terms of order 1 that is itself of order k^2, so below k = 0.25 it is
summed as its own power series, B(k) = sum over n >= 2 of (-1)^n (n-1)/(n+1) (2k)^n, which
has no cancellation. Above, the closed form is used.
"""

TIER = (17, "b")  # the tier that introduced this module

import math

from physics.fields.qed.constants import CLASSICAL_ELECTRON_RADIUS_FM, ELECTRON_REST_ENERGY_MEV

_R_E_SQUARED_M2 = (CLASSICAL_ELECTRON_RADIUS_FM * 1e-15) ** 2
_SERIES_BELOW = 0.25


def _bracket(k):
    """B(k) = 2(1+k)/(1+2k) - ln(1+2k)/k, without cancellation at small k."""
    if k < _SERIES_BELOW:
        u = 2.0 * k
        total = 0.0
        power = u * u
        for n in range(2, 400):
            term = (n - 1) / (n + 1) * power
            total += term if n % 2 == 0 else -term
            power *= u
            if abs(term) < 1e-18:
                break
        return total
    return 2.0 * (1.0 + k) / (1.0 + 2.0 * k) - math.log1p(2.0 * k) / k


def klein_nishina_over_re2(k):
    """sigma / r_e^2 at k = E / m_e c^2 (k >= 0, dimensionless)."""
    if k < 0:
        raise ValueError(f"the photon energy must not be negative, not {k}")
    if k == 0:
        return 8 * math.pi / 3
    first = (1.0 + k) / (k * k) * _bracket(k)
    second = math.log1p(2.0 * k) / (2.0 * k) - (1.0 + 3.0 * k) / ((1.0 + 2.0 * k) ** 2)
    return 2 * math.pi * (first + second)


def klein_nishina_cross_section(photon_energy_mev):
    """The Compton cross-section in square metres at a photon energy in MeV."""
    return klein_nishina_over_re2(photon_energy_mev / ELECTRON_REST_ENERGY_MEV) * _R_E_SQUARED_M2


def thomson_cross_section():
    """8 pi r_e^2 / 3 in square metres: the low-energy limit of the Klein-Nishina cross-section."""
    return 8 * math.pi / 3 * _R_E_SQUARED_M2
