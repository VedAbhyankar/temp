"""The modified Bessel function K_1 on the positive reals, by its integral representation (A17a.2).

    K_1(x) = integral from 0 to infinity of exp(-x cosh t) cosh t dt,   x > 0

(the representation K_nu(x) = integral exp(-x cosh t) cosh(nu t) dt, nu = 1; Abramowitz and Stegun 1964,
section 9.6; unread for this tier). The integrand is even in t, so the half-line integral is half the
whole-line one, and the trapezoidal rule on the whole line with step h is

    K_1(x) ~= h (f(0) / 2 + sum over j >= 1 of f(j h)),   f(t) = exp(-x cosh t) cosh t.

Error, labelled as an estimate. f is analytic in the strip |Im t| < pi / 2, and on the line Im t = d with
d = pi / 2 - 0.05 its modulus is exp(-x cosh(t) cos d) |cosh(t + i d)|, so the trapezoid's discretisation error
is bounded by 2 M / (exp(2 pi d / h) - 1), with M the integral of that modulus along the line (Trefethen and
Weideman 2014, unread). At h = 0.1 the factor exp(2 pi d / h) is about exp(94). The modulus's integral M is
at most about 2 / (x sin 0.05), since it is bounded by the integral of exp(-0.05 x cosh t) cosh t over the line.
So the discretisation error is below 1e-30 times 1 / x for every x >= 1e-6, and the relative error of K_1 is
below 1e-30 wherever K_1 is of order 1 / x. That bound weakens as exp(0.95 x) at large x, where K_1 falls as exp(-x):
there the integrand is close to the Gaussian exp(-x) exp(-x t^2 / 2) of width 1 / sqrt(x), and the trapezoid's
relative error on it is about 2 exp(-2 pi^2 / (x h^2)), an estimate from the Gaussian's Poisson sum. At a fixed
h = 0.1 that is 2e-9 at x = 100 and 1e-2 at x = 400 (measured against h = 0.01 in review). So above x = LARGE = 28
the step is shrunk to h sqrt(LARGE / x), which holds x h^2 at LARGE h^2 = 0.28 and the estimate at 2 exp(-70),
below 1e-30; the number of terms stays near 17. The binary64 sum of n terms carries a rounding of about n u relative
to the sum, u = 2^-53. The tests check the step against h = 0.05, the large-x asymptotic series, and x K_1(x)
going to one as x goes to zero.
"""

TIER = (17, "a")  # the tier that introduced this module

import math

from mathematics.core.quantity import UNIT_ROUNDOFF

STEP = 0.1  # h: the trapezoid's step; the discretisation error is below 1e-30 relative (see above)
_TAIL = 1e-17  # the terms are summed until one is below this share of the sum, past the peak
_CUTOFF = 40.0  # past x cosh t > 40 the integrand decays monotonically, and its tail is below e^-40
LARGE = 28.0  # above this x the step shrinks as sqrt(LARGE / x), so that x h^2 stays at LARGE h^2 (see above)


def k1(x, step=STEP):
    """K_1(x) for x > 0, in binary64, with the relative error estimated above (A17a.2 for the domain).

    The check on the line of the refusal: a K_1 argument must be above zero, since K_1 has a pole at zero and
    the field's sums use K_1 only at positive arguments m L."""
    if not x > 0.0:
        raise ValueError(f"K_1 is evaluated above zero; the argument is {x!r} (A17a.2)")
    if x > LARGE:
        step = step * math.sqrt(LARGE / x)  # the Gaussian width 1 / sqrt(x) keeps its share of steps (see above)
    total = 0.5 * math.exp(-x)  # f(0) / 2, with cosh 0 = 1
    count = 0
    while True:
        count += 1
        t = count * step
        cosh_t = math.cosh(t)
        arg = x * cosh_t
        if arg > 745.0:  # exp(-745) underflows binary64 to zero: the tail is gone
            break
        term = math.exp(-arg) * cosh_t
        total += term
        if arg > _CUTOFF and term <= _TAIL * total:
            break
    return step * total


def k1_asymptotic(x):
    """The large-x asymptotic series of K_1 to two terms, sqrt(pi / (2x)) exp(-x) (1 + 3/(8x) - 15/(128 x^2)),
    with the next term of order x^-3 (Abramowitz and Stegun 9.7.2, unread). A test check only."""
    return math.sqrt(math.pi / (2.0 * x)) * math.exp(-x) * (1.0 + 3.0 / (8.0 * x) - 15.0 / (128.0 * x * x))


ROUNDING_PER_TERM = UNIT_ROUNDOFF  # the rounding of one term of the trapezoid's sum, relative, as a unit
