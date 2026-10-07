"""Air drag's bound on the rebound Allen and Allen read, over their 2.05 m drop (decisions 9).

The scene's coefficient of restitution e is the ratio of the speed just after a bounce to the
speed just before it, in a vacuum. Allen and Allen read epsilon = sqrt(h_a / h_b) from the
heights of a ball dropped in air, and the drag slows it on the way down, so it strikes more
slowly than a ball in a vacuum would, and on the way up, so it rises less: the epsilon they
read is below the ball's e. How far below is bounded here, for the largest, lightest ball the
rules allow (BALL_LIMITS).

The drag. A sphere of diameter d moving at speed v through air of density rho and viscosity mu
feels the force F = (1/2) rho A C_D(Re) v^2, A = pi d^2 / 4, Re = rho v d / mu, C_D from
Morrison's correlation (`sphere_drag_coefficient`). The correlation is a sum whose first term,
24 / Re, is Stokes's law and falls away as Re grows, while the others settle near 0.4 between
Re = 10^4 and 10^5, a drop at speeds of 1 to 6 m/s for these balls. So the force is bounded by
a quadratic part and a small constant one:

    F <= (1/2) rho A C_P v^2 + F_X,

C_P the greatest C_D over Re >= 10^4 up to the greatest Re the drop reaches, F_X the greatest
excess of F over the quadratic part at the lower Re. Both are found for the density rho_hi and
the viscosity at either end of Maxwell's range, which gives the bound over the room's air (the
force at a given speed grows with the density while Re C_D grows with Re, true below
Re = 2.14 x 10^5, where the drag crisis begins, so the highest density bounds every
density). With kappa = rho A C_P / (2 m) and a_0 = F_X / m, the ball's speed obeys, falling a
distance z from rest, d(v^2)/dz = 2 (g - a_0 - kappa v^2), and rising, d(v^2)/dz = -2 (g + a_0
+ kappa v^2). The solutions give, for a ball of restitution e dropped from h_b:

    v_b^2 = ((g - a_0) / kappa) (1 - exp(-2 kappa h_b)),   v_a^2 = e^2 v_b^2,
    h_a = ln(1 + kappa v_a^2 / (g + a_0)) / (2 kappa),

and so epsilon^2 = h_a / h_b = ln(1 + e^2 ((g - a_0)/(g + a_0)) (1 - exp(-2 kappa h_b))) /
(2 kappa h_b). A drag that is greater at every speed slows the fall and shortens the rise
at every point, so the epsilon read lies between this bound, evaluated with the greatest
kappa and a_0 / g, and e. What it leaves out: a ball's seams, grooves and felt, which the
smooth sphere's correlation does not hold, the ball's spin, and any wind.
"""

import math

from engine.tier0_kinematics_scalar.quantity import DIMENSIONLESS, Quantity
from engine.tier1_vectors.angles import PI
from simulation.datasets import ball_limits
from simulation.datasets.ball_limits import BALL_LIMITS
from simulation.datasets.bounces import DROP_HEIGHT
from simulation.datasets.sound import SOUND
from simulation.datasets.transport import TRANSPORT

AIR_DENSITY = "dry air at 0 C and 760 mm Hg, density"
AIR_VISCOSITY = "viscosity of dry air at 0 C"
MAXWELL_SLOPE = 0.00365  # Table V of Maxwell (1866): mu = 0.01878 (1 + 0.00365 theta), theta in C
ROOM_CELSIUS = 40.0  # the air of the drop lies between 0 C and this, the viscosity's range
REYNOLDS_FLOOR = 1.0e4  # where the correlation's quadratic part takes over from Stokes's term
REYNOLDS_CEILING = 2.0e5  # Re * C_D rises with Re below 2.14e5 (tests/test_evidence_data.py)
SAMPLES = 4000  # Reynolds numbers sampled in each log-spaced span; the sampling error is
MARGIN = 1.001  # under 1e-4 of each figure, and each carries this share on top of it
ROUNDING = 1e-12  # the floats' rounding in exp, log and sqrt, on a range around 1


def sphere_drag_coefficient(re):
    """Morrison's correlation for the drag coefficient of a smooth sphere, equation (1):
    24/Re + 2.6 (Re/5) / (1 + (Re/5)^1.52) + 0.411 (Re/2.63e5)^-7.94 / (1 + (Re/2.63e5)^-8.00)
    + 0.25 (Re/1e6) / (1 + Re/1e6); not recommended above Re = 10^6."""
    first, second, third = re / 5.0, re / 2.63e5, re / 1.0e6
    return (
        24.0 / re
        + 2.6 * first / (1.0 + first**1.52)
        + 0.411 * second**-7.94 / (1.0 + second**-8.00)
        + 0.25 * third / (1.0 + third)
    )


def _span(low, high):
    """SAMPLES + 1 Reynolds numbers from low to high, evenly spaced in the logarithm."""
    step = math.log(high / low) / SAMPLES
    return [low * math.exp(step * i) for i in range(SAMPLES)] + [high]


class DragTerms:
    """The bound's figures for one ball: kappa (1/m), the constant deceleration a_0 over g,
    and the pieces they come from."""

    __slots__ = ("ball", "kappa", "excess_over_g", "coefficient", "force", "top", "mass")

    def __init__(self, ball, kappa, excess_over_g, coefficient, force, top, mass):
        self.ball, self.kappa, self.excess_over_g = ball, kappa, excess_over_g
        self.coefficient, self.force, self.top, self.mass = coefficient, force, top, mass


def _ball(ball):
    """(diameter, mass) of the largest, lightest regulation ball, in metres and kilograms: the
    paper names neither, and the balls are taken to be regulation balls (A7.22)."""
    if ball == "basketball":
        diameter = BALL_LIMITS[ball_limits.BASKETBALL_CIRCUMFERENCE].value.upper / PI.lower
        return diameter, BALL_LIMITS[ball_limits.BASKETBALL_MASS].value.lower
    diameter = BALL_LIMITS[ball_limits.TENNIS_DIAMETER].value.upper
    return diameter, BALL_LIMITS[ball_limits.TENNIS_MASS].value.lower


def drag_terms(ball, pull):
    """The drag's terms for "basketball" or "tennis", for the Earth's pull `pull` (a range):
    a smooth sphere's drag, Morrison's correlation, for the ball's limits (A7.22)."""
    diameter, mass = _ball(ball)  # A7.22: the largest, lightest regulation ball, smooth
    density = SOUND[AIR_DENSITY].range.upper
    air = TRANSPORT[AIR_VISCOSITY].range
    viscosities = (air.lower, air.upper * (1.0 + MAXWELL_SLOPE * ROOM_CELSIUS))
    fastest = math.sqrt(2.0 * pull.upper * DROP_HEIGHT.upper)
    coefficient, force, top = 0.0, 0.0, 0.0
    for viscosity in viscosities:
        reach = density * fastest * diameter / viscosity
        if reach >= REYNOLDS_CEILING:  # the correlation's rise of Re C_D ends at 2.14e5
            raise ValueError(f"the drop reaches Re = {reach:.3g}, past the drag crisis")
        coefficient_here = max(sphere_drag_coefficient(re) for re in _span(REYNOLDS_FLOOR, reach))
        excess = max(
            (sphere_drag_coefficient(re) - coefficient_here) * re * re
            for re in _span(1.0e-3, REYNOLDS_FLOOR)
        )
        force_here = max(0.0, excess) * math.pi * viscosity**2 / (8.0 * density)
        coefficient = max(coefficient, coefficient_here)
        force, top = max(force, force_here), max(top, reach)
    coefficient, force = coefficient * MARGIN, force * MARGIN
    area = math.pi * diameter * diameter / 4.0
    kappa = density * area * coefficient / (2.0 * mass)
    return DragTerms(ball, kappa, force / mass / pull.lower, coefficient, force, top, mass)


def height_ratio_root(restitution, terms):
    """The least epsilon = sqrt(h_a / h_b) a ball of this restitution gives over the drop."""
    kappa_h = terms.kappa * DROP_HEIGHT.upper
    share = (1.0 - terms.excess_over_g) / (1.0 + terms.excess_over_g)
    fall = 1.0 - math.exp(-2.0 * kappa_h)
    return math.sqrt(math.log(1.0 + restitution * restitution * share * fall) / (2.0 * kappa_h))


def rebound_range(restitution, terms):
    """The epsilon Allen and Allen would read for a ball of this restitution, as a range:
    from the drag's least value up to e itself (a vacuum)."""
    low, high = height_ratio_root(restitution.lower, terms), restitution.upper
    return Quantity((low + high) / 2.0, DIMENSIONLESS, radius=(high - low) / 2.0 + ROUNDING)
