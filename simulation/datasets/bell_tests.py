"""Bell's inequality in the laboratory: the CHSH figure S that a loophole-free test measured with
two electron spins 1.3 km apart, set beside the quantum and the local predictions (Tier 14c).

Hensen, Bernien et al., "Loophole-free Bell inequality violation using electron spins separated
by 1.3 kilometres", Nature 526, 682 (2015) (DOI 10.1038/nature15759; the preprint arXiv:1508.05949,
read in full for this record). Its section "Loophole-free Bell test results" gives S = 2.42 +- 0.20
from 245 trials. The 0.20 is the standard deviation of its "conventional" analysis (independent
trials, Gaussian statistics), under which a Gaussian local-realist model is rejected with p = 0.019;
its "complete" analysis (arbitrary memory, no assumed distribution) rejects every local-realist
model of space-like separated sites with p = 0.039.

The figure is copied as printed. The paper's +- is read as one standard uncertainty, the
convention every measured figure here takes (docs/guides/data.md). The quantum value 2 root 2 and the
local bound 2 are predictions. They enter the comparison through engine/tier14c_spin, and
are held outside this record.

Aspect, Grangier and Roger, Phys. Rev. Lett. 49, 91 (1982) (DOI 10.1103/PhysRevLett.49.91) is not
here: its APS page is refused from this sandbox (HTTP 403) and no figure was read from it, so its
figure is unverified and is not used. The Stern-Gerlach experiment is not here either: no source
for it was opened for this record.
"""

from engine.tier0_kinematics_scalar.quantity import DIMENSIONLESS
from simulation.data import Dataset, Source, measured

HENSEN = Source(
    "B. Hensen, H. Bernien, A. E. Dreau, A. Reiserer, N. Kalb, M. S. Blok, J. Ruitenberg, R. F. L. "
    "Vermeulen, R. N. Schouten, C. Abellan, W. Amaya, V. Pruneri, M. W. Mitchell, M. Markham, D. J. "
    "Twitchen, D. Elkouss, S. Wehner, T. H. Taminiau and R. Hanson, 'Loophole-free Bell inequality "
    "violation using electron spins separated by 1.3 kilometres', Nature 526, 682 (2015)",
    where="section 'Loophole-free Bell test results': S = 2.42 +- 0.20 from 245 trials, the 0.20 "
    "from the conventional analysis (p = 0.019); p = 0.039 under the complete analysis",
    url="https://doi.org/10.1038/nature15759",
)

BELL_TESTS = Dataset(
    "BELL_TESTS",
    "The CHSH figure S of a loophole-free Bell test with electron spins 1.3 km apart",
    HENSEN,
    [
        measured(
            "CHSH S, electron spins 1.3 km apart (Hensen et al., 2015)",
            "2.42",
            "0.20",
            DIMENSIONLESS,
            HENSEN,
            note="A measurement from 245 trials; the local bound 2 and the quantum value 2 root 2 "
            "are predictions, and are compared in engine/tier14c_spin.",
        ),
    ],
    note="One figure, from one experiment, with the paper's own uncertainty.",
)
