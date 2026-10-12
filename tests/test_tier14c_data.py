"""Tier 14c: the measured CHSH figure, set beside the quantum and the local predictions.

Hensen, Bernien et al., "Loophole-free Bell inequality violation using electron spins separated
by 1.3 kilometres", Nature 526, 682 (2015) (DOI 10.1038/nature15759; the preprint arXiv:1508.05949,
read in full for this file). Its section "Loophole-free Bell test results" gives S = 2.42 +- 0.20
from 245 trials, with p = 0.039 for a local-realist model under its "conventional" analysis.

Aspect, Grangier and Roger, Phys. Rev. Lett. 49, 91 (1982) (DOI 10.1103/PhysRevLett.49.91) is not
here: its APS page is refused from this sandbox (HTTP 403) and no figure was read from it, so its
figure is unverified and is not used.
"""

import math

HENSEN_S = 2.42
HENSEN_SIGMA = 0.20
QUANTUM = 2.0 * math.sqrt(2.0)
LOCAL = 2.0


def test_the_hensen_figure_agrees_with_the_quantum_value_within_three_sigma():
    separation = (QUANTUM - HENSEN_S) / HENSEN_SIGMA
    assert abs(separation) < 3.0


def test_the_hensen_figure_lies_within_three_sigma_of_the_local_bound_too():
    separation = (HENSEN_S - LOCAL) / HENSEN_SIGMA
    assert 2.0 < separation < 3.0  # above the bound at 2.1 sigma; the paper's own p = 0.039 is its test
