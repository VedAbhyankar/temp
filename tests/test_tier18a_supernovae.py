"""Tier 18a's fit of the Pantheon+SH0ES distances: the marginal chi-square, the table's count, and the scan.

The fit uses the release's diagonal errors only (assumption A18.2); the release's full covariance is not
read, so its correlated systematic errors are absent and the interval is wider or narrower than the release's.
"""

import math

from physics.cosmology.expansion.fit import chi2_at, marginal_chi2, scan_flat_lcdm
from simulation.datasets.pantheon_plus import table

ZS, MUS, SIGMAS = table()


def test_the_marginal_chi_square_ignores_a_common_offset():
    # the absolute magnitude M and H0 shift every modulus by one Delta: the marginal chi^2 is unchanged
    model = [30.0 + 0.1 * i for i in range(len(MUS))]
    shifted = [m + 5.0 for m in MUS]
    assert math.isclose(marginal_chi2(MUS, SIGMAS, model), marginal_chi2(shifted, SIGMAS, model), rel_tol=1e-9)


def test_the_table_keeps_the_supernovae_above_z_0_01():
    assert len(ZS) == 1590
    assert min(ZS) > 0.01 and max(ZS) < 2.3


def test_the_flat_lcdm_scan_puts_the_minimum_near_0_35_and_excludes_the_empty_and_eds_universes():
    grid = [round(0.30 + 0.01 * i, 2) for i in range(0, 11)]
    scan = scan_flat_lcdm(ZS, MUS, SIGMAS, grid)
    best = min(scan, key=lambda p: p[1])
    assert 0.32 <= best[0] <= 0.37, best
    eds = chi2_at(ZS, MUS, SIGMAS, 1.0, 0.0)
    empty = chi2_at(ZS, MUS, SIGMAS, 0.0, 0.0)
    assert eds - best[1] > 100.0
    assert empty - best[1] > 25.0
