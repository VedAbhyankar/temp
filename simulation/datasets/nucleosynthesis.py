"""The primordial helium fraction that Tier 18b's estimate is set beside (Tier 18b, slice 8).

Aver, Olive and Skillman (2015), arXiv:1503.08146, read from the abstract on 2026-10-19: from a regression of helium-4
abundances in metal-poor extragalactic H II regions to zero metallicity, Y_p = 0.2449 +/- 0.0040 (the 2015 paper's own
measurement, a standard uncertainty as printed). The same abstract gives the BBN result, Y_p = 0.2470 +/- 0.0002, from the
Planck determination of the baryon density: a prediction, a different quantity from the measurement, carried beside it.
The least count of both is the printed digit, 0.0001. The paper's text, and its journal reference, are not read here.
"""

from engine.tier0_kinematics_scalar.quantity import DIMENSIONLESS
from simulation.data import Dataset, Source, measured

AVER_2015 = Source(
    "K. A. Aver, K. A. Olive and E. D. Skillman, 'The effects of He I λ10830 on helium abundance determinations', "
    "arXiv:1503.08146 (2015)",
    where="the abstract: 'we determine Y_p = 0.2449 +/- 0.0040' (a regression to zero metallicity, the measurement); "
    "'consistent with the BBN result, Y_p = 0.2470 +/- 0.0002, based on the Planck determination of the baryon density' "
    "(the prediction). The journal reference and the paper's text are not read in this build.",
    url="https://arxiv.org/abs/1503.08146",
)

PRIMORDIAL_HELIUM = Dataset(
    "PRIMORDIAL_HELIUM",
    "The primordial helium mass fraction Y_p: the 2015 measurement and the BBN prediction from the Planck baryon density",
    AVER_2015,
    [
        measured(
            "Aver et al. 2015 measured Y_p",
            "0.2449",
            "0.0040",
            DIMENSIONLESS,
            AVER_2015,
            note="Y_p = 0.2449 +/- 0.0040 from the abstract (regression to zero metallicity); least count 0.0001",
        ),
        measured(
            "BBN prediction Y_p from the Planck baryon density",
            "0.2470",
            "0.0002",
            DIMENSIONLESS,
            AVER_2015,
            note="Y_p = 0.2470 +/- 0.0002 from the abstract (the BBN result; a prediction); least count 0.0001",
        ),
    ],
    note="Y_p is the helium-4 mass fraction; the measurement and the prediction are different quantities.",
)
