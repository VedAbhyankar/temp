"""Tier 15c.2: a simple gravitational lens, the thin-lens equation for a point mass (A15c.5 to A15c.7).

A point mass M at distance D_l, a source at D_s behind it, and D_ls the lens-source distance. A ray from the source
that passes the mass at an angle theta (from the lens-observer axis, as seen by the observer) is bent by the first-order
deflection of deflection.py. Its angle to the source's direction, beta, obeys the thin-lens equation

    beta = theta - theta_E² / theta,        theta_E² = (D_ls / D_s) delta(D_l),

with delta(b) = 4GM/(c² b) the deflection of 15c at impact parameter b. The second form evaluates delta at b = D_l, the
lens's own distance: setting beta = 0 in the lens equation gives theta_E = (D_ls/D_s) 4GM/(c² D_l theta_E), whose square is
the form above. The lens equation itself is beta = theta - (D_ls/D_s) alpha(D_l theta), with alpha the deflection at the
impact parameter D_l theta, and alpha = theta_E²/theta on the ring's own geometry.

The equation is a quadratic in theta: theta² - beta theta - theta_E² = 0, with the two roots

    theta_± = (beta ± sqrt(beta² + 4 theta_E²)) / 2 = theta_E (u ± sqrt(u² + 4)) / 2,   u = beta / theta_E.

Its discriminant is positive for every beta, so every source has exactly two images, one on each side of the lens: the
image at theta_+ lies outside the Einstein ring, the one at theta_- inside it, on the far side of the mass.

Magnifications. The lensed flux is the ratio of an image's solid angle to the unlensed source's. For a point lens, with
A = (u² + 2)/(2u sqrt(u² + 4)), the magnitudes are |mu_+| = A + 1/2 for the image outside the ring and |mu_-| = A - 1/2 for
the inside image. The signed magnification of the inside image is negative: its parity is odd, so the image is inverted.
So mu_+ = A + 1/2 and mu_- = 1/2 - A, and the total magnification |mu_+| + |mu_-| = 2A = (u² + 2)/(u sqrt(u² + 4)).
Check: as u -> infinity, mu_+ -> 1 and mu_- -> 0 (no lensing); as u -> 0 the total goes as 1/u, the ring's divergence.

Ranges. Every number is a Quantity: theta_E carries the range of its inputs (GM, D_l, D_s, D_ls, each with its record's or
exact range), propagated by monotone corners (theta_E² rises with GM and D_ls and falls with D_l and D_s); the images and
the magnifications are then Quantity arithmetic on theta_E and u, whose ranges are proven. Floats are used only inside the
deflection (the float function of 15c), with a labelled rounding margin of 1e-14 relative widened round the corners.

Derivation and the literature: docs/notes/tier_notes/tier15c.md (Schneider, Ehlers and Falco 1992; Einstein 1936, to read).
"""

TIER = (15, "c")  # the tier that introduced this module

import math

from mathematics.core.quantity import DIMENSIONLESS, METRE, Quantity, sqrt
from physics.relativity.general import deflection
from physics.relativity.general.shapiro import AU
from physics.gravitation.units import SUN_GM

C = deflection.C_SPEED  # m/s, exact (Tier 15b's constant, the one 15c's deflection uses)
GM_SUN_FLOAT = float(SUN_GM.value)
PI = Quantity(math.pi, DIMENSIONLESS, radius=0.5 * math.ulp(math.pi))
AU_Q = Quantity(AU, METRE)  # exact (IAU 2012 B2)
PARSEC_Q = AU_Q * Quantity(648000.0) / PI  # exact in definition: 648000/pi astronomical units (IAU 2015 B2 note)
KPC_Q = PARSEC_Q * Quantity(1000.0)
KPC_M = KPC_Q.value
ROUNDING = 1.0e-14  # labelled: the float chain's rounding (the deflection's few operations), relative, widened round its corners
ONE_HALF = Quantity(0.5)


def _positive(name, value):
    if not value > 0.0:
        raise ValueError(f"{name} is above zero (A15c.5), not {value}")
    return value


def einstein_radius(gm, d_l, d_s, d_ls, c=C):
    """theta_E = sqrt((D_ls/D_s) delta(D_l)), radians: the Einstein radius of a point lens of GM (A15c.5 to A15c.7).

    delta is Tier 15c's first-order deflection at impact parameter D_l. Requires 0 < D_l < D_s and D_ls > 0: the
    lens lies between the observer and the source, and the source's distance from the lens is D_ls."""
    _positive("A15c.5: GM", gm)
    _positive("A15c.5: D_l", d_l)
    _positive("A15c.5: D_ls", d_ls)
    if not d_l < d_s:
        raise ValueError(f"A15c.5: the lens lies between the observer and the source, D_l = {d_l} is below D_s = {d_s}")
    return math.sqrt((d_ls / d_s) * deflection.first_order_deflection(gm, d_l, c))


def _range(nominal, low, high):
    """A dimensionless range from a nominal value and two corner values, widened by the labelled rounding."""
    margin = ROUNDING * abs(nominal)
    return Quantity.from_ends(nominal, min(low, high) - margin, max(low, high) + margin)


def einstein_radius_range(gm, d_l, d_s, d_ls, c=C):
    """theta_E as a Quantity: the range spanned by the corners of the inputs' ranges (A15c.5).

    gm, d_l, d_s and d_ls are Quantities (their ranges are the inputs' uncertainties; exact distances have zero width).
    theta_E rises with GM and D_ls and falls with D_l and D_s, so the corners (GM, D_ls) low with (D_l, D_s) high, and the
    reverse, bound it. The inputs are taken as independent: a caller that builds D_ls = D_s - D_l passes it as its own
    Quantity, and the proven range then contains the dependence's effect (a wider, honest bound)."""
    nominal = einstein_radius(gm.value, d_l.value, d_s.value, d_ls.value, c)
    low = einstein_radius(gm.lower, d_l.upper, d_s.upper, d_ls.lower, c)
    high = einstein_radius(gm.upper, d_l.lower, d_s.lower, d_ls.upper, c)
    return _range(nominal, low, high)


def einstein_radius_range_example():
    """The Sun as a lens at D_l = 1 kpc, a source at D_s = 2 kpc, D_ls = D_s - D_l = 1 kpc (A15c.6): the example of the
    trigger test. The distances are exact in their definitions, so their ranges are the arithmetic's rounding."""
    d_l = KPC_Q
    d_s = KPC_Q * Quantity(2.0)
    d_ls = d_s - d_l
    return einstein_radius_range(SUN_GM, d_l, d_s, d_ls, C)


def _as_quantity(u):
    return u if isinstance(u, Quantity) else Quantity(float(u))


def image_count(u):
    """The number of images of a point lens, 2 for every source position: the discriminant u² + 4 is positive (A15c.5)."""
    if u * u + 4.0 <= 0.0:  # never: u² + 4 >= 4 for real u
        raise ValueError("A15c.5: the discriminant u² + 4 is positive for every real u")
    return 2


def image_angles(u, theta_e):
    """theta_± = theta_E (u ± sqrt(u² + 4))/2, as Quantities in radians: the two images of a source at u = beta/theta_E."""
    u = _as_quantity(u)
    root = sqrt(u * u + 4)
    return {"plus": theta_e * (u + root) * ONE_HALF, "minus": theta_e * (u - root) * ONE_HALF}


def magnifications(u):
    """The signed magnifications mu_+ (outside the ring) and mu_- (inside, negative parity) and the total |mu_+| + |mu_-|.

    A = (u² + 2)/(2u sqrt(u² + 4)); mu_+ = A + 1/2, mu_- = 1/2 - A, total = 2A (derived in the module docstring)."""
    u = _as_quantity(u)
    amplitude = (u * u + 2) / (2 * u * sqrt(u * u + 4))
    plus = amplitude + ONE_HALF
    minus = ONE_HALF - amplitude
    return {"plus": plus, "minus": minus, "total": plus - minus}
