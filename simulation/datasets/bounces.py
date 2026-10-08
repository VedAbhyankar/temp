"""A basketball's and a tennis ball's coefficient of restitution, measured, with its uncertainty.

M. Allen dropped a basketball from the top of a door, 2.05 m above the floor, filmed the
bounce with a phone, and read the rebound height from the frames with a vernier caliper;
three drops at each of fifteen internal pressures. The same release height served a tennis
ball heated and cooled to seven temperatures. The coefficient of restitution is the
square root of the rebound height over the release height, both from the ground to the
ball's bottom. The authors give each figure's estimated uncertainty, Delta epsilon, and do not
say of what kind. They fit their model to each table by minimising chi^2, the sum of the squared
differences between model and data "weighted by the uncertainty in the measurements" (their
Eq. 15, the squares over Delta epsilon_i^2), and find chi^2 = 13.4 for the fifteen basketball
points and 3.3 for the seven tennis points. That statistic is the sum of squared residuals in
units of a standard deviation, so the authors treat each Delta epsilon as one: the reason for
reading it so here (A0.40). The paper names no mass or size for either ball: the limits that
bound them are in BALL_LIMITS. Figures are copied as printed.
"""

from engine.tier0_kinematics_scalar.quantity import DIMENSIONLESS, METRE, decimal
from simulation.data import Dataset, Source, measured

ALLEN_2024 = Source(
    "M. Allen and B. Allen, 'Modeling the bounce of a gas-filled ball', arXiv:2202.03034v2 "
    "[physics.ed-ph] (26 December 2024); the first author collected the temperature data "
    "for his IB Diploma Physics Internal Assessment (reference [1] there)",
    where="Table I, 'The coefficient of restitution and its uncertainty for a basketball at 15 "
    "different internal pressures'; Table II, 'for a tennis ball at different temperatures, "
    "and the estimated uncertainty'; section VII: 'we drop a basketball from the top of a door "
    "(h_b = 2.05 m) and video the bounce with a mobile phone', 'repeated three times for 15 "
    "different internal pressures', and 'estimate its uncertainty'",
    url="https://arxiv.org/abs/2202.03034",
)

DROP_HEIGHT = decimal("2.05", METRE)  # h_b, to the ball's bottom: section VII, as printed

BASKETBALL = (  # (internal pressure in psi, epsilon, its uncertainty), Table I
    ("14.7", "0.407", "0.009"), ("15.7", "0.582", "0.012"), ("16.7", "0.674", "0.014"),
    ("17.7", "0.718", "0.015"), ("18.45", "0.727", "0.015"), ("18.7", "0.755", "0.016"),
    ("19.7", "0.768", "0.016"), ("20.7", "0.783", "0.016"), ("21.7", "0.806", "0.016"),
    ("22.7", "0.824", "0.017"), ("23.7", "0.836", "0.017"), ("24.45", "0.834", "0.019"),
    ("25.7", "0.856", "0.017"), ("26.45", "0.865", "0.017"), ("27.7", "0.869", "0.018"),
)  # fmt: skip
TENNIS = (  # (temperature in kelvin, epsilon, its uncertainty), Table II
    ("251", "0.447", "0.023"), ("274", "0.621", "0.014"), ("278", "0.629", "0.005"),
    ("293", "0.704", "0.009"), ("323", "0.766", "0.008"), ("343", "0.801", "0.021"),
    ("353", "0.813", "0.004"),
)  # fmt: skip


def basketball(psi):
    """The label of the basketball's figure at this internal pressure, in psi (a text)."""
    return f"Basketball at {psi} psi, restitution"


def is_basketball(label):
    """Whether a label of this dataset is a basketball's figure."""
    return label.startswith("Basketball")


def tennis(kelvin):
    """The label of the tennis ball's figure at this temperature, in kelvin (a text)."""
    return f"Tennis ball at {kelvin} K, restitution"


BOUNCES = Dataset(
    "BOUNCES",
    "A basketball's restitution by pressure and a tennis ball's by temperature",
    ALLEN_2024,
    [
        measured(
            basketball(p),
            e,
            d,
            DIMENSIONLESS,
            ALLEN_2024,
            note="Three drops from 2.05 m onto a level floor; the uncertainty is the "
            "authors' estimate.",
        )
        for p, e, d in BASKETBALL
    ]
    + [
        measured(
            tennis(t),
            e,
            d,
            DIMENSIONLESS,
            ALLEN_2024,
            note="A tennis ball heated or cooled, dropped from 2.05 m; the uncertainty "
            "is the authors' estimate.",
        )
        for t, e, d in TENNIS
    ],
    note="The coefficient is the one for a ball striking a floor, a collision with a body that "
    "does not move. The kind of uncertainty is not stated; the authors' chi^2 (Eq. 15) treats it "
    "as a standard deviation, and it is read so.",
)
