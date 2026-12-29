"""A material's refractive index against wavelength: Sellmeier's and Cauchy's formulas.

Sellmeier's formula comes from electrons bound by springs, each kind resonating at its own
wavelength: n^2 - 1 = sum of B_j lambda^2 / (lambda^2 - C_j). Far from every resonance it
falls to Cauchy's n = A + B / lambda^2. A formula holds over the wavelengths its source fitted,
and outside them it is refused (A11.62). The coefficients are data and live with their sources
in simulation/datasets/.

Derivation: docs/notes/tier_notes/tier11d.md, "Why light slows in glass" and "Newton's prism".
"""

TIER = (11, "d")  # the tier that introduced this module

from mathematics.core.quantity import DIMENSIONLESS, METRE, Quantity, require, sqrt

SQUARE_METRE = METRE * METRE


class Dispersion:
    """A material's index as a function of the vacuum wavelength, over the range its formula
    was fitted to (A11.62). Called with a wavelength, it gives n with its range."""

    def __init__(self, name, formula, shortest, longest, spread=0.0):
        self.name, self.formula = name, formula
        self.shortest = require(shortest, METRE, "the shortest wavelength")
        self.longest = require(longest, METRE, "the longest wavelength")
        self.spread = spread  # the formula's stated accuracy in n, added to every value

    def __call__(self, wavelength):
        require(wavelength, METRE, "a wavelength")
        if wavelength.lower < self.shortest.lower or wavelength.upper > self.longest.upper:
            raise ValueError(  # A11.62: a dispersion formula holds within its fitted range
                f"{self.name}'s index is fitted from {self.shortest} to {self.longest}, "
                f"and {wavelength} lies outside (A11.62)"
            )
        found = self.formula(wavelength)
        return found.widened_by(Quantity(self.spread)) if self.spread else found

    def __repr__(self):
        return f"Dispersion({self.name!r})"


def sellmeier(strengths, resonances):
    """Sellmeier's formula as a function of the wavelength (A11.62):

        n^2 = 1 + sum of B_j lambda^2 / (lambda^2 - C_j)

    strengths: the B_j, pure numbers; resonances: the C_j, in square metres."""
    pairs = [
        (require(b, DIMENSIONLESS, "a strength B"), require(c, SQUARE_METRE, "a resonance C"))
        for b, c in zip(strengths, resonances)
    ]

    def index(wavelength):
        square = wavelength * wavelength
        total = Quantity(1.0)
        for b, c in pairs:
            total = total + b * square / (square - c)
        return sqrt(total)

    return index


def cauchy(constant, slope):
    """Cauchy's two-term formula, n = A + B / lambda^2, B in square metres (A11.62)."""
    require(slope, SQUARE_METRE, "Cauchy's B")

    def index(wavelength):
        return constant + slope / (wavelength * wavelength)

    return index


def cauchy_through(first, second):
    """Cauchy's A and B through two (wavelength, n) pairs: a labelled fit, exact at both."""
    (l1, n1), (l2, n2) = first, second
    b = (n1 - n2) / (1.0 / (l1 * l1) - 1.0 / (l2 * l2))
    return n1 - b / (l1 * l1), b


def abbe_number(n_d, n_f, n_c):
    """nu_d = (n_d - 1) / (n_F - n_C): how little a glass spreads the colours; 64.17 for N-BK7."""
    return (n_d - 1.0) / (n_f - n_c)


def group_index(dispersion, wavelength, step=None):
    """n_g = n - lambda dn/dlambda, the index a pulse's envelope travels by: c / n_g. The
    derivative by a central difference over `step`, a hundredth of the wavelength unless given;
    its error estimated by the same difference at half the step (A11.62)."""
    h = wavelength * 0.01 if step is None else step
    wide = (dispersion(wavelength + h) - dispersion(wavelength - h)) / (h * 2.0)
    narrow = (dispersion(wavelength + h * 0.5) - dispersion(wavelength - h * 0.5)) / h
    slope = narrow.widened_by(abs(narrow - wide))
    return dispersion(wavelength) - wavelength * slope
