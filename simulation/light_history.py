"""Readings for Tier 11c's historical presets: the light Fizeau's toothed wheel lets back.

Fizeau's wheel (1849) has N teeth and N gaps of equal width round its rim. Light leaves through
a gap, goes to a mirror 8633 m away and back, and meets the wheel again after 2 L / c. By then
the wheel has turned by theta = omega 2 L / c, and the returning beam, as wide as a gap, falls
on the gap it left by, on a tooth, or across both. Derivation: docs/tier_notes/tier11c.md,
"The historical presets".
"""

import math

from engine.tier0_kinematics_scalar.quantity import DIMENSIONLESS, Quantity, between, decimal


def _share_at(phase):
    """The share let back at a phase of the pitch, phase = N theta / (2 pi):
        s = 1 - 2 |phase - round(phase)|, the overlap of a gap-wide beam with a gap."""
    return 1.0 - 2.0 * abs(phase - round(phase))


def light_let_back(theta, teeth):
    """The share of the returning light the wheel lets through, as a range, for a turn theta
    (a dimensionless Quantity, radians) on a wheel of `teeth` teeth; 0 at a full eclipse.

    The share is the triangle wave 1 - 2 |phase - round(phase)| of the phase N theta / (2 pi),
    so its least and largest over theta's range are found at the range's ends, at a darkness
    (a half-integer phase) inside it, and at a full gap (an integer phase) inside it."""
    low, high = (teeth * theta.lower / (2.0 * math.pi), teeth * theta.upper / (2.0 * math.pi))
    low, high = math.nextafter(low, -math.inf), math.nextafter(high, math.inf)
    shares = [_share_at(low), _share_at(high)]
    if math.floor(low - 0.5) != math.floor(high - 0.5):
        shares.append(0.0)  # a full eclipse lies inside the range
    if math.floor(low) != math.floor(high):
        shares.append(1.0)  # a gap lies wholly on the beam inside the range
    least, largest = max(min(shares), 0.0), min(max(shares), 1.0)
    return between(Quantity(least, DIMENSIONLESS), Quantity(largest, DIMENSIONLESS))


def first_eclipse_rate(teeth, distance, c):
    """The wheel's turns a second at the first eclipse: in 2 L / c it turns half a pitch,
        f = c / (4 N L)."""
    return c / (decimal(str(4 * teeth), DIMENSIONLESS) * distance)
