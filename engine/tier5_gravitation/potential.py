"""Forces from potentials, derived exactly (A5.4).

A body of mass m in a potential phi(x), a scalar field in J/kg, has the potential
energy U(x) = m phi(x), in joules, and the force F = -grad U = m g, where
g = -grad phi is the field, a vector field in m/s^2 (N/kg). The force points
down the slope of U: along the direction in which U falls fastest, with the size
of that fall per metre. The engine takes the gradient by dual numbers
(calculus.gradient, A5.18): the derivative's exact value within its range, with
no step to choose and no error to guess, as a difference quotient would need.
"""

from engine.tier5_gravitation import calculus
from engine.tier5_gravitation.calculus import Dual, sqrt

__all__ = ["Dual", "force_from", "sqrt"]


def force_from(potential_energy, position):
    """F = -grad U at `position` (A5.4): U, a scalar function of a position vector
    in joules, differentiated along each axis in turn, exactly, by dual numbers
    (calculus.gradient, A5.18); the force comes out in J/m = N."""
    return -calculus.gradient(potential_energy, position)
